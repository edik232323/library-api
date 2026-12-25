from datetime import date, timedelta
from smtplib import SMTPException

import pytest
from django.core import mail
from django.utils import timezone

from catalog.models import Book
from config.celery import app
from notifications.services import get_anniversary_dates
from notifications.tasks import send_anniversary_books, send_new_books
from users.models import User


@pytest.fixture
def today(monkeypatch):
    value = date(2026, 12, 25)
    monkeypatch.setattr('notifications.services.timezone.localdate', lambda: value)
    return value


def test_anniversary_dates():
    dates = get_anniversary_dates(date(2026, 12, 25), [5, 10, 20])
    assert dates == [date(2021, 12, 25), date(2016, 12, 25), date(2006, 12, 25)]


def test_anniversary_dates_on_february_28():
    assert get_anniversary_dates(date(2025, 2, 28), [5]) == [date(2020, 2, 28), date(2020, 2, 29)]
    assert get_anniversary_dates(date(2024, 2, 28), [20]) == [date(2004, 2, 28)]


def test_anniversary_dates_on_february_29():
    assert get_anniversary_dates(date(2024, 2, 29), [5, 20]) == [date(2004, 2, 29)]


def test_new_books_email(user, book):
    old_book = Book.objects.create(title='Старая книга', isbn='0000000000001', publication_date=date(2000, 1, 1))
    Book.objects.filter(id=book.id).update(created_at=timezone.now() - timedelta(hours=23))
    Book.objects.filter(id=old_book.id).update(created_at=timezone.now() - timedelta(hours=25))

    assert send_new_books() == 1
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ['reader@example.com']
    assert 'Белый пароход' in mail.outbox[0].body
    assert 'Чингиз Айтматов' in mail.outbox[0].body
    assert 'Старая книга' not in mail.outbox[0].body


def test_no_new_books(user):
    assert send_new_books() == 0
    assert mail.outbox == []


@pytest.mark.parametrize('years', [5, 10, 20])
def test_anniversary_email(user, book, today, years):
    Book.objects.filter(id=book.id).update(publication_date=today.replace(year=today.year - years))
    assert send_anniversary_books() == 1
    assert f'Белый пароход (Чингиз Айтматов): {years} лет' in mail.outbox[0].body


@pytest.mark.parametrize('publication_date', [date(2019, 12, 25), date(2016, 12, 24), date(2026, 12, 25)])
def test_no_anniversary_books(user, book, today, publication_date):
    Book.objects.filter(id=book.id).update(publication_date=publication_date)
    assert send_anniversary_books() == 0
    assert mail.outbox == []


def test_email_is_sent_only_to_active_users_with_email(user, book):
    User.objects.create_user('second', 'second@example.com', 'StrongPass123')
    User.objects.create_user('blocked', 'blocked@example.com', 'StrongPass123', is_active=False)
    User.objects.create_user('noemail', '', 'StrongPass123')

    assert send_new_books() == 2
    recipients = [message.to for message in mail.outbox]
    assert sorted(recipients) == [['reader@example.com'], ['second@example.com']]


def test_email_is_repeated_only_for_failed_user(user, book, monkeypatch):
    User.objects.create_user('second', 'second@example.com', 'StrongPass123')
    calls = []

    def fake_send_mail(subject, text, from_email, recipients):
        calls.append(recipients[0])
        if calls == ['reader@example.com']:
            raise SMTPException

    monkeypatch.setattr('notifications.tasks.send_mail', fake_send_mail)
    send_new_books()
    assert calls == ['reader@example.com', 'reader@example.com', 'second@example.com']


def test_schedule_tasks_are_registered():
    app.loader.import_default_modules()
    for item in app.conf.beat_schedule.values():
        assert item['task'] in app.tasks
