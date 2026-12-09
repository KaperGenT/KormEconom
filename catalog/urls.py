from django.urls import path

from . import views

urlpatterns = [
    path("catalog/<int:pk>/", views.feed_detail, name="feed_detail"),
    path("catalog/", views.feed_list, name="feed_list"),
    path("", views.home, name="home"),
]
