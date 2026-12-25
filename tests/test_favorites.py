import pytest
from django.db import IntegrityError

from catalog.models import Book
from favorites.models import Favorite
from users.models import User

URL = '/api/v1/favorites/'


@pytest.fixture
def other_user(db):
    return User.objects.create_user('other', 'other@example.com', 'StrongPass123')


def test_favorite_str(user, book):
    favorite = Favorite.objects.create(user=user, book=book)
    assert str(favorite) == 'reader: Белый пароход'


def test_favorite_is_unique(user, book):
    Favorite.objects.create(user=user, book=book)
    with pytest.raises(IntegrityError):
        Favorite.objects.create(user=user, book=book)


def test_add_favorite(auth_client, user, book):
    response = auth_client.post(URL, {'book': book.id})
    assert response.status_code == 201
    assert response.data['book']['title'] == 'Белый пароход'
    assert Favorite.objects.filter(user=user, book=book).exists()


def test_add_favorite_twice(auth_client, book):
    auth_client.post(URL, {'book': book.id})
    response = auth_client.post(URL, {'book': book.id})
    assert response.status_code == 200
    assert Favorite.objects.count() == 1


@pytest.mark.parametrize('data', [{}, {'book': 999}, {'book': 'abc'}])
def test_add_wrong_book(auth_client, data):
    response = auth_client.post(URL, data)
    assert response.status_code == 400
    assert 'book' in response.data


def test_user_from_request_is_ignored(auth_client, user, other_user, book):
    auth_client.post(URL, {'book': book.id, 'user': other_user.id})
    assert Favorite.objects.get().user == user


def test_list_contains_only_own_books(auth_client, user, other_user, book):
    other_book = Book.objects.create(title='Чужая книга', isbn='0000000000001', publication_date='2000-01-01')
    Favorite.objects.create(user=user, book=book)
    Favorite.objects.create(user=other_user, book=other_book)
    response = auth_client.get(URL)
    assert response.status_code == 200
    assert response.data['count'] == 1
    assert response.data['results'][0]['book']['id'] == book.id


def test_list_has_no_extra_queries(auth_client, user, author, genre, django_assert_num_queries):
    for number in range(5):
        book = Book.objects.create(title=f'Книга {number}', isbn=f'{number:013}', publication_date='2000-01-01')
        book.authors.add(author)
        book.genres.add(genre)
        Favorite.objects.create(user=user, book=book)
    with django_assert_num_queries(4):
        auth_client.get(URL)


def test_delete_favorite(auth_client, user, book):
    Favorite.objects.create(user=user, book=book)
    response = auth_client.delete(f'{URL}{book.id}/')
    assert response.status_code == 204
    assert not Favorite.objects.exists()
    assert Book.objects.filter(id=book.id).exists()


def test_delete_book_not_in_favorites(auth_client, other_user, book):
    Favorite.objects.create(user=other_user, book=book)
    response = auth_client.delete(f'{URL}{book.id}/')
    assert response.status_code == 404
    assert Favorite.objects.filter(user=other_user).exists()


def test_clear_favorites(auth_client, user, other_user, book):
    Favorite.objects.create(user=user, book=book)
    Favorite.objects.create(user=other_user, book=book)
    response = auth_client.delete(URL)
    assert response.status_code == 204
    assert not Favorite.objects.filter(user=user).exists()
    assert Favorite.objects.filter(user=other_user).count() == 1


def test_guest_has_no_access(api_client, book):
    assert api_client.get(URL).status_code == 401
    assert api_client.post(URL, {'book': book.id}).status_code == 401
    assert api_client.delete(URL).status_code == 401
    assert api_client.delete(f'{URL}{book.id}/').status_code == 401
