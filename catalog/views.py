from django.http import HttpResponse


def home(request):
    return HttpResponse("КормЭконом — учебный каталог сельскохозяйственных кормов")
