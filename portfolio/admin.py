"""Регистрация моделей в административной панели."""

from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Artwork, Inquiry, Technique


admin.site.register(Technique)
admin.site.register(Artwork, SimpleHistoryAdmin)
admin.site.register(Inquiry)
