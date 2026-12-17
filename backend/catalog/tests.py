from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Comparison, Feed, Producer


class APITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)
        users = get_user_model()
        cls.user = users.objects.create_user(username="demo", password="Example-$sample12")
        cls.other = users.objects.create_user(username="other")
        cls.staff = users.objects.create_user(username="staff", is_staff=True)
        cls.pair = list(Feed.objects.filter(animal="poultry").values_list("pk", flat=True))

    def test_seed_and_search(self):
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Producer.objects.count(), 4)
        self.assertEqual(Feed.objects.count(), 8)
        result = self.client.get("/api/feeds/", {"q": "ЯЧМЕНЬ", "animal": "cattle", "max_price": 31})
        self.assertEqual([x["name"] for x in result.json()], ["Молочный баланс"])
        result = self.client.get("/api/feeds/", {"animal": "poultry", "sort": "cheap"})
        self.assertEqual([x["price"] for x in result.json()], [28, 42])
        self.assertEqual(self.client.get("/api/feeds/", {"max_price": -1}).status_code, 400)

    def test_roles_and_crud(self):
        client = APIClient()
        body = {"name":"Тестовый завод","region":"Край","site":"","description":"Описание"}
        self.assertEqual(client.post("/api/producers/", body).status_code, 403)
        client.force_login(self.user)
        self.assertEqual(client.post("/api/producers/", body).status_code, 403)
        client.force_login(self.staff)
        result = client.post("/api/producers/", body)
        self.assertEqual(result.status_code, 201)
        url = f"/api/producers/{result.json()['id']}/"
        self.assertEqual(client.get(url).status_code, 200)
        self.assertEqual(client.patch(url, {"region":"Область"}, format="json").status_code, 200)
        self.assertEqual(client.delete(url).status_code, 204)
        self.assertEqual(client.delete(f"/api/producers/{Producer.objects.first().pk}/").status_code, 400)

    def test_comparison_validation_and_ownership(self):
        client = APIClient()
        path = "/api/comparisons/"
        body = {"title":"Птица","feed_ids":self.pair}
        self.assertEqual(client.post(path, body, format="json").status_code, 403)
        self.assertEqual(client.post("/api/preview/", {"feed_ids":self.pair}, format="json").status_code, 200)
        client.force_login(self.user)
        mixed = [self.pair[0], Feed.objects.exclude(animal="poultry").first().pk]
        for feed_ids in (self.pair[:1], [self.pair[0]]*2, mixed, [self.pair[0], 999999]):
            with self.subTest(feed_ids=feed_ids):
                self.assertEqual(client.post(path, dict(body, feed_ids=feed_ids), format="json").status_code, 400)
        result = client.post(path, body, format="json")
        self.assertEqual(result.status_code, 201)
        url = f"{path}{result.json()['id']}/"
        self.assertEqual(len(result.json()["feeds"]), 2)
        client.force_login(self.other)
        self.assertEqual(client.get(path).json(), [])
        self.assertEqual(client.get(url).status_code, 404)
        self.assertEqual(client.delete(url).status_code, 404)
        client.force_login(self.staff)
        self.assertEqual(client.delete(f"/api/feeds/{self.pair[0]}/").status_code, 400)
        self.assertEqual(client.patch(f"/api/feeds/{self.pair[0]}/", {"animal":"pigs"}, format="json").status_code, 400)
        client.force_login(self.user)
        self.assertEqual(client.patch(url, {"title":"Обновлённое"}, format="json").status_code, 200)
        self.assertEqual(Comparison.objects.get().title, "Обновлённое")
        self.assertEqual(client.delete(url).status_code, 204)

    def test_login_csrf_and_logout(self):
        client = APIClient(enforce_csrf_checks=True)
        path = "/api/session/"
        body = {"username":"demo","password":"Example-$sample12"}
        self.assertEqual(client.post(path, body, format="json").status_code, 403)
        token = client.get(path).json()["csrf"]
        result = client.post(path, body, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["username"], "demo")
        self.assertEqual(client.delete(path, HTTP_X_CSRFTOKEN=result.json()["csrf"]).json()["username"], None)

    def test_preview_input(self):
        client = APIClient()
        for value in ([], {"feed_ids": "12"}, {"feed_ids": self.pair * 2},
                      {"feed_ids": [1.5, 2]}, {"feed_ids": [2**70, 1]}):
            with self.subTest(value=value):
                self.assertEqual(client.post("/api/preview/", value, format="json").status_code, 400)

    def test_feed_crud_and_three_feeds(self):
        client = APIClient()
        client.force_login(self.staff)
        body = dict(producer=Producer.objects.first().pk, name="Тест", animal="poultry",
                    composition="Ячмень", protein="15.0", price=30)
        path = "/api/feeds/"
        for changes in (dict(price=0), dict(protein=101), dict(producer=2**70)):
            self.assertEqual(client.post(path, body | changes, format="json").status_code, 400)
        result = client.post(path, body, format="json")
        self.assertEqual(result.status_code, 201)
        pk = result.json()["id"]
        url = f"{path}{pk}/"
        self.assertEqual(client.get(url).json()["name"], "Тест")
        self.assertEqual(client.patch(url, {"price": 31}, format="json").json()["price"], 31)
        preview = client.post("/api/preview/", {"feed_ids": self.pair + [pk]}, format="json")
        self.assertEqual(len(preview.json()), 3)
        self.assertEqual(client.delete(url).status_code, 204)
