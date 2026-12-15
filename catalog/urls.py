from django.urls import path

from . import views

urlpatterns = [
    path("compare/", views.compare, name="compare"),
    path("producers/<int:pk>/", views.producer_detail, name="producer_detail"),
    path("producers/", views.producer_list, name="producer_list"),
    path("catalog/<int:pk>/", views.feed_detail, name="feed_detail"),
    path("catalog/", views.feed_list, name="feed_list"),
    path("", views.home, name="home"),
]
