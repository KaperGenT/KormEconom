from django import forms

from .models import Feed

SORT_CHOICES = (
    ("", "По названию"),
    ("cheap", "Сначала дешевле"),
    ("protein", "Больше протеина"),
)


class FeedFilterForm(forms.Form):
    q = forms.CharField(label="Поиск", max_length=100, required=False, widget=forms.TextInput(attrs={"placeholder": "Корм, состав, производитель или регион"}))
    animal = forms.ChoiceField(label="Животные", choices=[("", "Все животные"), *Feed.Animal.choices], required=False)
    region = forms.ChoiceField(label="Регион", required=False)
    max_price = forms.IntegerField(label="Цена до, ₽/кг", min_value=1, max_value=1_000_000, required=False)
    sort = forms.ChoiceField(label="Сортировка", choices=SORT_CHOICES, required=False)

    def __init__(self, *args, regions=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["region"].choices = [("", "Все регионы"), *((name, name) for name in regions)]
