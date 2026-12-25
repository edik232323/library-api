from calendar import isleap
from datetime import date, timedelta

from django.conf import settings
from django.utils import timezone

from catalog.models import Book


def get_new_books():
    day_ago = timezone.now() - timedelta(days=1)
    return Book.objects.filter(created_at__gte=day_ago).prefetch_related('authors')


def get_anniversary_dates(today, years):
    dates = []
    for count in years:
        year = today.year - count
        if today.month == 2 and today.day == 29 and not isleap(year):
            continue
        dates.append(today.replace(year=year))
        if today.month == 2 and today.day == 28 and not isleap(today.year) and isleap(year):
            dates.append(date(year, 2, 29))
    return dates


def get_anniversary_books():
    dates = get_anniversary_dates(timezone.localdate(), settings.ANNIVERSARY_YEARS)
    return Book.objects.filter(publication_date__in=dates).prefetch_related('authors')


def get_book_line(book):
    authors = ', '.join(str(author) for author in book.authors.all())
    return f'{book.title} ({authors})'
