"""Формы административной панели портфолио."""

from django import forms

from .models import Inquiry
from .validators import validate_artwork_for_sale


class InquiryAdminForm(forms.ModelForm):
    """Форма создания и редактирования запроса о покупке."""

    class Meta:
        """Настройки формы."""

        model = Inquiry
        fields = ("artwork", "owner", "message")

    def clean_artwork(self):
        """Проверяет работу при создании или изменении связи."""
        artwork = self.cleaned_data["artwork"]

        if self.instance.pk is None or artwork.pk != self.instance.artwork_id:
            validate_artwork_for_sale(artwork)

        return artwork
