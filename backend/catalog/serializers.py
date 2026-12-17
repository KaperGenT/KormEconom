from django.db import transaction
from rest_framework import serializers

from .models import Comparison, ComparisonItem, Feed, Producer


class CatalogReference(serializers.PrimaryKeyRelatedField):
    def to_internal_value(self, data):
        if isinstance(data, str) and data.isascii() and data.isdecimal() and len(data) <= 19:
            data = int(data)
        if type(data) is not int or not 1 <= data < 2**63:
            raise serializers.ValidationError("Некорректный идентификатор.")
        return super().to_internal_value(data)


class ProducerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producer
        fields = ("id", "name", "region", "site", "description")


class FeedSerializer(serializers.ModelSerializer):
    producer = CatalogReference(queryset=Producer.objects.all())
    producer_name = serializers.CharField(source="producer.name", read_only=True)
    region = serializers.CharField(source="producer.region", read_only=True)
    animal_label = serializers.CharField(source="get_animal_display", read_only=True)

    class Meta:
        model = Feed
        fields = ("id", "producer", "producer_name", "region", "name", "animal",
                  "animal_label", "composition", "protein", "price")

    def validate_animal(self, value):
        if self.instance and value != self.instance.animal and self.instance.comparison_items.exists():
            raise serializers.ValidationError("Корм используется в сохранённых сравнениях.")
        return value


class ComparisonSerializer(serializers.ModelSerializer):
    feed_ids = serializers.ListField(
        child=CatalogReference(queryset=Feed.objects.all()), write_only=True,
        min_length=2, max_length=3,
    )
    feeds = FeedSerializer(many=True, read_only=True)

    class Meta:
        model = Comparison
        fields = ("id", "title", "feed_ids", "feeds", "updated_at")

    def validate_feed_ids(self, feeds):
        if len(feeds) not in (2, 3) or len({feed.pk for feed in feeds}) != len(feeds):
            raise serializers.ValidationError("Укажите 2–3 разных корма.")
        if len({feed.animal for feed in feeds}) != 1:
            raise serializers.ValidationError("Выберите корма для одной группы животных.")
        return feeds

    @transaction.atomic
    def create(self, validated_data):
        feeds = validated_data.pop("feed_ids")
        comparison = Comparison.objects.create(**validated_data)
        ComparisonItem.objects.bulk_create(
            [ComparisonItem(comparison=comparison, feed=feed) for feed in feeds]
        )
        return comparison

    @transaction.atomic
    def update(self, instance, validated_data):
        feeds = validated_data.pop("feed_ids", None)
        comparison = super().update(instance, validated_data)
        if feeds is not None:
            comparison.feeds.set(feeds)
        return comparison
