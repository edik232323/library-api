#!/bin/sh
set -e

python manage.py migrate
python manage.py collectstatic --noinput
python manage.py shell -c "
from django.core.management import call_command
from catalog.models import Genre
if not Genre.objects.exists():
    call_command('loaddata', 'genres')
"
python manage.py createsuperuser --noinput || true

celery -A config worker -B -l info --concurrency=1 -s /tmp/celerybeat-schedule &

exec gunicorn config.wsgi --bind 0.0.0.0:${PORT:-10000} --workers 2
