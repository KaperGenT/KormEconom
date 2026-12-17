from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Producer(models.Model):
    name = models.CharField("Название", max_length=120, unique=True)
    region = models.CharField("Регион", max_length=100)
    site = models.URLField("Сайт", blank=True)
    description = models.TextField("Описание")

    class Meta:
        ordering = ["name"]
        verbose_name = "производитель"
        verbose_name_plural = "производители"

    def __str__(self):
        return self.name


class Feed(models.Model):
    class Animal(models.TextChoices):
        CATTLE = "cattle", "КРС"
        POULTRY = "poultry", "Птица"
        PIGS = "pigs", "Свиньи"
        SHEEP = "sheep", "Овцы и козы"

    producer = models.ForeignKey(Producer, on_delete=models.PROTECT, related_name="feeds", verbose_name="Производитель")
    name = models.CharField("Название", max_length=120)
    animal = models.CharField("Для кого", max_length=12, choices=Animal.choices)
    composition = models.TextField("Состав")
    protein = models.DecimalField("Протеин, %", max_digits=4, decimal_places=1,
                                  validators=[MinValueValidator(0), MaxValueValidator(100)])
    price = models.PositiveIntegerField("Цена за кг, ₽", validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["name", "pk"]
        verbose_name = "корм"
        verbose_name_plural = "корма"
        constraints = [models.UniqueConstraint(fields=["producer", "name"], name="unique_producer_feed")]

    def __str__(self):
        return self.name


class Comparison(models.Model):
    owner = models.ForeignKey("auth.User", on_delete=models.CASCADE, related_name="feed_comparisons")
    title = models.CharField(max_length=100)
    feeds = models.ManyToManyField(Feed, through="ComparisonItem")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-pk"]


class ComparisonItem(models.Model):
    comparison = models.ForeignKey(Comparison, on_delete=models.CASCADE, related_name="items")
    feed = models.ForeignKey(Feed, on_delete=models.PROTECT, related_name="comparison_items")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["comparison", "feed"], name="unique_comparison_feed"),
        ]
