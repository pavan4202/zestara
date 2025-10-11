"""This file registers the Classification and Video models with the Django admin site."""
from django.contrib import admin
from .models import *

admin.site.register(Classification)
admin.site.register(Video)