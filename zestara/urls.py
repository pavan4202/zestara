"""zestara URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from video import views

urlpatterns = [
    # Admin site
    path('admin/', admin.site.urls),

    # App-specific URLs
    path('users/', include('users.urls')),
    path('myadmin/', include('myadmin.urls')),
    path('video/', include('video.urls')),
    path('comment/', include('comment.urls')),

    # Home page
    path('', views.IndexView.as_view(), name='home'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)