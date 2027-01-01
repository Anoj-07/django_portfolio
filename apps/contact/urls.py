from django.urls import path
from . import views

app_name = 'contact'

urlpatterns = [
    path('', views.ContactCreateView.as_view(), name='form'),
    path('success/', views.contact_success, name='success'),
    path('subscribe/', views.subscribe_newsletter, name='subscribe'),
    # Messages are read and marked as replied in the admin.
]
