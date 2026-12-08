from django.contrib import admin

from .models import Feed, Producer


@admin.register(Producer)
class ProducerAdmin(admin.ModelAdmin):
    list_display = ("name", "region")
    search_fields = ("name", "region")


@admin.register(Feed)
class FeedAdmin(admin.ModelAdmin):
    list_display = ("name", "animal", "producer", "protein", "price")
    list_filter = ("animal", "producer")
    search_fields = ("name", "producer__name")
    list_select_related = ("producer",)
