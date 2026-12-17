from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Создать пользователя demo и сотрудника catalog-admin с выбранными паролями."

    @transaction.atomic
    def handle(self, *args, **options):
        users = get_user_model()
        for username, staff in (("demo", False), ("catalog-admin", True)):
            if users.objects.filter(username=username).exists():
                self.stdout.write(f"{username} уже существует.")
                continue
            user = users(username=username, is_staff=staff)
            password = getpass(f"Пароль для {username}: ")
            try:
                validate_password(password, user)
            except ValidationError as exc:
                raise CommandError(" ".join(exc.messages)) from exc
            user.set_password(password)
            user.save()
            if staff:
                user.user_permissions.set(Permission.objects.filter(
                    content_type__app_label="catalog", content_type__model__in=["feed", "producer"],
                ))
            self.stdout.write(f"Создан {username}.")
