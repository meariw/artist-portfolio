"""Регистрация моделей в административной панели."""

from django.contrib import admin

from .models import Artwork, Inquiry, Technique

admin.site.register(Technique)
admin.site.register(Artwork)
admin.site.register(Inquiry)
