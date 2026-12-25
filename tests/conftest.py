from datetime import date

import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from catalog.models import Author, Book, Genre
from config.celery import app
from users.models import User


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture(autouse=True)
def run_tasks_without_worker():
    app.conf.task_always_eager = True


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user('reader', 'reader@example.com', 'StrongPass123')


@pytest.fixture
def auth_client(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def author(db):
    return Author.objects.create(
        first_name='Чингиз',
        last_name='Айтматов',
        date_of_birth=date(1928, 12, 12),
        date_of_death=date(2008, 6, 10),
    )


@pytest.fixture
def genre(db):
    return Genre.objects.create(name='Роман')


@pytest.fixture
def book(author, genre):
    book = Book.objects.create(
        title='Белый пароход',
        isbn='9785170000012',
        publication_date=date(1970, 1, 1),
    )
    book.authors.add(author)
    book.genres.add(genre)
    return book
