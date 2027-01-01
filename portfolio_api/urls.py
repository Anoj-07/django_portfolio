"""
URL configuration for portfolio_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import os
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.resume.views import ResumePageView
from apps.users.views import HomePageView

# Read admin URL from env so bots scanning /admin/ get a 404 in production.
# Set ADMIN_URL=secretpanel2025/ in your Render env vars.
_admin_url = os.environ.get('ADMIN_URL', 'admin/')

urlpatterns = [
    path('', HomePageView.as_view(), name='home'),
    path(_admin_url, admin.site.urls),
    
    # App URLs
    path('blog/', include('apps.blog.urls')),
    path('projects/', include('apps.projects.urls')),
    path('contact/', include('apps.contact.urls')),
    # apps.users.urls is left out: its pages have no templates, so they only raised errors.
    path('chat/', include('apps.chatbot.urls')),
    path('experience/', ResumePageView.as_view(), name='experience'),
    path('resume/', include('apps.resume.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
