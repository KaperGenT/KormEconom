from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Feed, Producer

PRODUCERS = [
    ("Волжский рацион", "Самарская область", "Зерновые смеси и гранулированные корма для хозяйств Поволжья."),
    ("Северное поле", "Вологодская область", "Комбикорма для молочных хозяйств и птицеферм."),
    ("АгроСмесь Юг", "Краснодарский край", "Кормовые смеси на основе пшеницы, кукурузы и масличных культур."),
    ("Уральские корма", "Свердловская область", "Рационы для жвачных животных и откорма свиней."),
]
FEEDS = [
    (0, "Молочный баланс", "cattle", "Ячмень, пшеничные отруби, подсолнечный жмых", "18.0", 31),
    (0, "Зерновая основа", "pigs", "Пшеница, ячмень, горох", "16.0", 25),
    (1, "Старт для цыплят", "poultry", "Кукуруза, соевый шрот, пшеница", "21.0", 42),
    (1, "Рацион для дойных коров", "cattle", "Овёс, рапсовый шрот, минеральная добавка", "19.5", 36),
    (2, "Смесь для несушек", "poultry", "Кукуруза, пшеница, подсолнечный шрот", "17.0", 28),
    (2, "Гранулы для откорма", "pigs", "Ячмень, кукуруза, горох", "17.5", 33),
    (3, "Травяные гранулы", "sheep", "Люцерна, луговые травы, овёс", "15.0", 27),
    (3, "Зимняя смесь", "sheep", "Ячмень, травяная мука, жмых", "14.5", 29),
]


class Command(BaseCommand):
    help = "Добавить учебные примеры кормов и производителей."

    @transaction.atomic
    def handle(self, *args, **options):
        producers = []
        for name, region, description in PRODUCERS:
            producer, _ = Producer.objects.get_or_create(
                name=name, defaults={"region": region, "description": description}
            )
            producers.append(producer)
        for index, name, animal, composition, protein, price in FEEDS:
            Feed.objects.get_or_create(
                producer=producers[index], name=name,
                defaults={"animal": animal, "composition": composition, "protein": protein, "price": price},
            )
        self.stdout.write(self.style.SUCCESS("Учебные данные готовы."))
