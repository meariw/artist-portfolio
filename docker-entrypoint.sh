#!/bin/sh
set -e

python manage.py migrate --noinput

if [ ! -f /data/.initialized ]; then
    python manage.py create_demo_users
    python manage.py loaddata demo_data

    python manage.py shell <<'PYTHON'
from django.contrib.auth import get_user_model
from portfolio.models import Inquiry

User = get_user_model()

Inquiry.objects.get_or_create(
    owner=User.objects.get(username="anna"),
    artwork_id=1,
    message="Хочу приобрести эту работу.",
)

Inquiry.objects.get_or_create(
    owner=User.objects.get(username="boris"),
    artwork_id=3,
    message="Хочу приобрести натюрморт.",
)
PYTHON

    python manage.py populate_history --auto

    touch /data/.initialized
fi

exec python manage.py runserver 0.0.0.0:8000