from django.urls import path
from . import views

app_name = 'contact'

urlpatterns = [
    path('', views.ContactCreateView.as_view(), name='form'),
    path('success/', views.contact_success, name='success'),
    path('subscribe/', views.subscribe_newsletter, name='subscribe'),
    path('messages/', views.MessageListView.as_view(), name='list'),
    path('message/<int:pk>/mark-replied/', views.mark_message_as_replied, name='mark_replied'),
]
