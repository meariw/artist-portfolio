"""Создание демонстрационных пользователей."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """Команда создания демонстрационных пользователей."""

    help = "Создаёт демонстрационных пользователей"

    def handle(self, *args, **options):
        """Создаёт пользователей и назначает права."""
        user_model = get_user_model()

        users = [
            ("anna", "AnnaDemo123", False, False),
            ("boris", "BorisDemo123", False, False),
            ("admin", "AdminDemo123", True, True),
            ("manager", "ManagerDemo123", True, False),
        ]

        group, _ = Group.objects.get_or_create(
            name="Менеджеры каталога"
        )

        permissions = Permission.objects.filter(
            content_type__app_label="portfolio",
            content_type__model__in=[
                "technique", "artwork", "inquiry"
            ],
        )

        group.permissions.set(permissions)

        for username, password, is_staff, is_superuser in users:
            user, created = user_model.objects.get_or_create(
                username=username,
                defaults={
                    "is_staff": is_staff,
                    "is_superuser": is_superuser,
                },
            )

            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f"Создан пользователь: {username}")
                )
            else:
                self.stdout.write(f"Пользователь уже существует: {username}")

            if username == "manager":
                user.groups.add(group)
