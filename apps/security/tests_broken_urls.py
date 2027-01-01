"""URLs for the test of the 500 page: every address raises an error."""
from django.urls import path


def broken(request):
    raise RuntimeError('secret detail')


urlpatterns = [path('', broken)]
