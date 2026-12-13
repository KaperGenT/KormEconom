from django.shortcuts import get_object_or_404, render

from .models import Feed, Producer


def home(request):
    return render(request, "home.html")


def feed_list(request):
    feeds = Feed.objects.select_related("producer")
    return render(request, "feed_list.html", {"feeds": feeds})


def feed_detail(request, pk):
    feed = get_object_or_404(Feed.objects.select_related("producer"), pk=pk)
    return render(request, "feed_detail.html", {"feed": feed})


def producer_list(request):
    return render(request, "producer_list.html", {"producers": Producer.objects.all()})


def producer_detail(request, pk):
    producer = get_object_or_404(Producer, pk=pk)
    feeds = producer.feeds.select_related("producer")
    return render(request, "producer_detail.html", {"producer": producer, "feeds": feeds})
