from django.shortcuts import get_object_or_404, render

from .forms import FeedFilterForm
from .models import Feed, Producer


def home(request):
    return render(request, "home.html")


def feed_list(request):
    feeds = Feed.objects.select_related("producer")
    regions = Producer.objects.order_by("region").values_list("region", flat=True).distinct()
    form = FeedFilterForm(request.GET, regions=regions)
    if form.is_valid():
        filters = form.cleaned_data
        if filters["region"]:
            feeds = feeds.filter(producer__region=filters["region"])
        if filters["q"]:
            q = filters["q"].casefold()
            # Python casefold keeps Cyrillic search case-insensitive on SQLite.
            ids = [
                feed.pk for feed in feeds
                if any(q in value.casefold()
                       for value in (feed.name, feed.composition, feed.producer.name, feed.producer.region))
            ]
            feeds = feeds.filter(pk__in=ids)
        if filters["animal"]:
            feeds = feeds.filter(animal=filters["animal"])
        if filters["max_price"]:
            feeds = feeds.filter(price__lte=filters["max_price"])
        if filters["sort"] == "cheap":
            feeds = feeds.order_by("price", "name", "pk")
        elif filters["sort"] == "protein":
            feeds = feeds.order_by("-protein", "name", "pk")
    return render(request, "feed_list.html", {"feeds": feeds, "filter_form": form})


def feed_detail(request, pk):
    feed = get_object_or_404(Feed.objects.select_related("producer"), pk=pk)
    return render(request, "feed_detail.html", {"feed": feed})


def producer_list(request):
    return render(request, "producer_list.html", {"producers": Producer.objects.all()})


def producer_detail(request, pk):
    producer = get_object_or_404(Producer, pk=pk)
    feeds = producer.feeds.select_related("producer")
    return render(request, "producer_detail.html", {"producer": producer, "feeds": feeds})


def compare(request):
    # Limit the selection size and accept only bounded numeric primary keys.
    selected = list(dict.fromkeys(
        int(value) for value in request.GET.getlist("feed")
        if value.isascii() and value.isdigit() and 1 <= len(value) <= 10
    ))
    by_id = Feed.objects.select_related("producer").in_bulk(selected[:3])
    feeds = [by_id[pk] for pk in selected[:3] if pk in by_id]
    return render(request, "compare.html", {"feeds": feeds, "too_many": len(selected) > 3})
