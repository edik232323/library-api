from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from users.models import User

from .services import get_anniversary_books, get_book_line, get_new_books


@shared_task(autoretry_for=(OSError,), retry_backoff=60, max_retries=3)
def send_email(email, subject, text):
    send_mail(subject, text, settings.DEFAULT_FROM_EMAIL, [email])


def send_email_to_users(subject, text):
    emails = User.objects.filter(is_active=True).exclude(email='').order_by('id').values_list('email', flat=True)
    for email in emails:
        send_email.delay(email, subject, text)
    return len(emails)


@shared_task
def send_new_books():
    books = get_new_books()
    if not books:
        return 0
    lines = [get_book_line(book) for book in books]
    text = 'За последние сутки в библиотеке появились книги:\n\n' + '\n'.join(lines)
    return send_email_to_users('Новые книги в библиотеке', text)


@shared_task
def send_anniversary_books():
    books = get_anniversary_books()
    if not books:
        return 0
    year = timezone.localdate().year
    lines = [f'{get_book_line(book)}: {year - book.publication_date.year} лет' for book in books]
    text = 'Сегодня юбилей публикации у книг:\n\n' + '\n'.join(lines)
    return send_email_to_users('Юбилеи книг', text)
