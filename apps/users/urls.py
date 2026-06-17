from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('profile/<str:username>/', views.UserProfileDetailView.as_view(), name='detail'),
    path('profile/edit/', views.UserProfileUpdateView.as_view(), name='edit'),
    path('contributors/', views.user_list, name='list'),
]
