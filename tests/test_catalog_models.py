from datetime import date

import pytest
from django.db import IntegrityError

from catalog.models import Book, Genre


def test_models_str(author, genre, book):
    assert str(author) == 'Чингиз Айтматов'
    assert str(genre) == 'Роман'
    assert str(book) == 'Белый пароход'


def test_genre_name_is_unique(genre):
    with pytest.raises(IntegrityError):
        Genre.objects.create(name='Роман')


def test_book_isbn_is_unique(book):
    with pytest.raises(IntegrityError):
        Book.objects.create(title='Другая книга', isbn=book.isbn, publication_date=date(2000, 1, 1))


def test_book_can_have_several_genres(book):
    book.genres.add(Genre.objects.create(name='Драма'))
    assert book.genres.count() == 2
