from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.ProjectListView.as_view(), name='list'),
    path('project/<slug:slug>/', views.ProjectDetailView.as_view(), name='detail'),
    # Create/Update/Delete are handled via Django admin only
]
