"""This file registers the Comment model with the Django admin site."""
from django.contrib import admin
from .models import *

admin.site.register(Comment)