from django.urls import path
from . import views

app_name = 'resume'

urlpatterns = [
    path('<str:kind>/add/', views.EntryCreateView.as_view(), name='add'),
    path('<str:kind>/<int:pk>/edit/', views.EntryUpdateView.as_view(), name='edit'),
    path('<str:kind>/<int:pk>/delete/', views.EntryDeleteView.as_view(), name='delete'),
]
