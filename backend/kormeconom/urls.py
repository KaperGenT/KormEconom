from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from catalog.api import ComparisonViewSet, FeedViewSet, ProducerViewSet, SessionView, preview

router = DefaultRouter()
router.register("feeds", FeedViewSet)
router.register("producers", ProducerViewSet)
router.register("comparisons", ComparisonViewSet, basename="comparison")
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/session/", SessionView.as_view()),
    path("api/preview/", preview),
    path("api/", include(router.urls)),
]
