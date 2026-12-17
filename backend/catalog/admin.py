from django.contrib import admin

from .models import Feed, Producer


@admin.register(Producer)
class ProducerAdmin(admin.ModelAdmin):
    list_display = ("name", "region")
    search_fields = ("name", "region")


@admin.register(Feed)
class FeedAdmin(admin.ModelAdmin):
    list_display = ("name", "producer", "animal", "price", "protein")
    list_filter = ("animal", "producer")
    search_fields = ("name", "composition")

    def get_readonly_fields(self, request, obj=None):
        return ("animal",) if obj and obj.comparison_items.exists() else ()
