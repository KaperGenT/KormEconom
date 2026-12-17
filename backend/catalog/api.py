from collections.abc import Mapping

from django.contrib.auth import authenticate, login, logout
from django.db.models import Prefetch, ProtectedError
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import serializers, viewsets
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import BasePermission, IsAuthenticated, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Comparison, Feed, Producer
from .serializers import ComparisonSerializer, FeedSerializer, ProducerSerializer


def session_data(request):
    user = request.user
    return {
        "username": user.get_username() if user.is_authenticated else None,
        "is_staff": user.is_authenticated and user.is_staff,
        "csrf": get_token(request),
    }


@method_decorator(csrf_protect, name="dispatch")
class SessionView(APIView):
    def get(self, request):
        return Response(session_data(request))

    def post(self, request):
        credentials = serializers.Serializer(data=request.data)
        credentials.fields["username"] = serializers.CharField(max_length=150)
        credentials.fields["password"] = serializers.CharField(max_length=256, trim_whitespace=False)
        credentials.is_valid(raise_exception=True)
        user = authenticate(request, **credentials.validated_data)
        if user is None:
            raise ValidationError({"detail": "Неверный логин или пароль."})
        login(request, user)
        request.user = user
        return Response(session_data(request))

    def delete(self, request):
        logout(request)
        return Response(session_data(request))


class StaffWrites(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or request.user.is_staff


class CatalogViewSet(viewsets.ModelViewSet):
    permission_classes = [StaffWrites]

    def perform_destroy(self, instance):
        try:
            super().perform_destroy(instance)
        except ProtectedError as exc:
            raise ValidationError({"detail": "Запись используется в других данных."}) from exc


class ProducerViewSet(CatalogViewSet):
    queryset = Producer.objects.all()
    serializer_class = ProducerSerializer


class FeedFilters(serializers.Serializer):
    q = serializers.CharField(max_length=120, required=False, allow_blank=True)
    animal = serializers.ChoiceField(choices=Feed.Animal.choices, required=False)
    region = serializers.CharField(max_length=100, required=False)
    max_price = serializers.IntegerField(min_value=1, max_value=2147483647, required=False)
    sort = serializers.ChoiceField(choices=["cheap", "protein"], required=False)


class FeedViewSet(CatalogViewSet):
    queryset = Feed.objects.select_related("producer")
    serializer_class = FeedSerializer

    def filter_queryset(self, queryset):
        if self.action != "list":
            return queryset
        filters = FeedFilters(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        values = filters.validated_data
        for param, lookup in (("animal", "animal"), ("region", "producer__region"), ("max_price", "price__lte")):
            if param in values:
                queryset = queryset.filter(**{lookup: values[param]})
        term = values.get("q", "").casefold()
        if term:
            matches = [
                feed.pk for feed in queryset
                if any(term in value.casefold() for value in (
                    feed.name, feed.composition, feed.producer.name, feed.producer.region,
                ))
            ]
            queryset = queryset.filter(pk__in=matches)
        if values.get("sort") == "cheap":
            return queryset.order_by("price", "name", "pk")
        if values.get("sort") == "protein":
            return queryset.order_by("-protein", "name", "pk")
        return queryset


class ComparisonViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ComparisonSerializer

    def get_queryset(self):
        return Comparison.objects.filter(owner=self.request.user).prefetch_related(
            Prefetch("feeds", queryset=Feed.objects.select_related("producer"))
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


@api_view(["POST"])
def preview(request):
    if not isinstance(request.data, Mapping):
        raise ValidationError({"detail": "Передайте JSON-объект с полем feed_ids."})
    data = ComparisonSerializer(data={"title": "Предпросмотр", "feed_ids": request.data.get("feed_ids")})
    data.is_valid(raise_exception=True)
    return Response(FeedSerializer(data.validated_data["feed_ids"], many=True).data)
