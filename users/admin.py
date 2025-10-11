"""This file registers the User model with the Django admin site."""
from django.contrib import admin
from .models import User

admin.site.register(User)