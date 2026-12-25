import pytest

from catalog.models import Author, Book, Genre


@pytest.fixture
def book_data(author, genre):
    return {
        'title': 'Плаха',
        'summary': 'Роман о добре и зле',
        'isbn': '9785170000029',
        'authors': [author.id],
        'genres': [genre.id],
        'publication_date': '1986-01-01',
    }


def test_genres_list(api_client, genre):
    response = api_client.get('/api/v1/genres/')
    assert response.status_code == 200
    assert response.data['results'] == [{'id': genre.id, 'name': 'Роман'}]


def test_genres_are_read_only(auth_client):
    response = auth_client.post('/api/v1/genres/', {'name': 'Драма'})
    assert response.status_code == 405


def test_authors_list_and_detail(api_client, author):
    response = api_client.get('/api/v1/authors/')
    assert response.status_code == 200
    assert response.data['count'] == 1

    response = api_client.get(f'/api/v1/authors/{author.id}/')
    assert response.status_code == 200
    assert response.data['last_name'] == 'Айтматов'


def test_create_author_without_date_of_death(auth_client):
    data = {'first_name': 'Иван', 'last_name': 'Петров', 'date_of_birth': '1980-05-01'}
    response = auth_client.post('/api/v1/authors/', data)
    assert response.status_code == 201
    assert response.data['date_of_death'] is None


def test_create_author_with_wrong_dates(auth_client):
    data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'date_of_birth': '1980-05-01',
        'date_of_death': '1970-05-01',
    }
    response = auth_client.post('/api/v1/authors/', data)
    assert response.status_code == 400
    assert 'date_of_death' in response.data


def test_update_author(auth_client, author):
    response = auth_client.patch(f'/api/v1/authors/{author.id}/', {'biography': 'Писатель'})
    assert response.status_code == 200
    author.refresh_from_db()
    assert author.biography == 'Писатель'


def test_update_author_with_wrong_date_of_death(auth_client, author):
    response = auth_client.patch(f'/api/v1/authors/{author.id}/', {'date_of_death': '1900-01-01'})
    assert response.status_code == 400


def test_delete_author(auth_client, author):
    response = auth_client.delete(f'/api/v1/authors/{author.id}/')
    assert response.status_code == 204
    assert not Author.objects.exists()


def test_delete_author_with_books(auth_client, author, book):
    response = auth_client.delete(f'/api/v1/authors/{author.id}/')
    assert response.status_code == 409
    assert Author.objects.filter(id=author.id).exists()


def test_books_list_and_detail(api_client, book):
    response = api_client.get('/api/v1/books/')
    assert response.status_code == 200
    assert response.data['count'] == 1

    response = api_client.get(f'/api/v1/books/{book.id}/')
    assert response.status_code == 200
    assert response.data['authors'][0]['last_name'] == 'Айтматов'
    assert response.data['genres'][0]['name'] == 'Роман'


def test_book_not_found(api_client, db):
    response = api_client.get('/api/v1/books/999/')
    assert response.status_code == 404


def test_create_book(auth_client, book_data):
    drama = Genre.objects.create(name='Драма')
    book_data['genres'].append(drama.id)
    response = auth_client.post('/api/v1/books/', book_data)
    assert response.status_code == 201
    assert len(response.data['genres']) == 2
    assert response.data['authors'][0]['last_name'] == 'Айтматов'


def test_create_book_without_authors(auth_client, book_data):
    response = auth_client.post('/api/v1/books/', {**book_data, 'authors': []}, format='json')
    assert response.status_code == 400
    assert 'authors' in response.data


def test_create_book_with_same_isbn(auth_client, book, book_data):
    book_data['isbn'] = book.isbn
    response = auth_client.post('/api/v1/books/', book_data)
    assert response.status_code == 400
    assert 'isbn' in response.data


@pytest.mark.parametrize('isbn', ['517000002X', '5170000029', '9785170000029'])
def test_correct_isbn(auth_client, book_data, isbn):
    book_data['isbn'] = isbn
    response = auth_client.post('/api/v1/books/', book_data)
    assert response.status_code == 201


@pytest.mark.parametrize('isbn', ['123', '12345678901', 'abcdefghij', '978517000002X', '978-517-0002'])
def test_wrong_isbn(auth_client, book_data, isbn):
    book_data['isbn'] = isbn
    response = auth_client.post('/api/v1/books/', book_data)
    assert response.status_code == 400
    assert 'isbn' in response.data


def test_update_book(auth_client, book):
    response = auth_client.patch(f'/api/v1/books/{book.id}/', {'title': 'Новое название'})
    assert response.status_code == 200
    book.refresh_from_db()
    assert book.title == 'Новое название'


def test_delete_book(auth_client, book):
    response = auth_client.delete(f'/api/v1/books/{book.id}/')
    assert response.status_code == 204
    assert not Book.objects.exists()


def test_guest_cannot_change_data(api_client, author, book, book_data):
    assert api_client.post('/api/v1/books/', book_data).status_code == 401
    assert api_client.patch(f'/api/v1/books/{book.id}/', {'title': 'Тест'}).status_code == 401
    assert api_client.delete(f'/api/v1/books/{book.id}/').status_code == 401
    assert api_client.delete(f'/api/v1/authors/{author.id}/').status_code == 401


def test_books_pagination(api_client, author, db):
    for number in range(21):
        Book.objects.create(title=f'Книга {number}', isbn=f'{number:013}', publication_date='2000-01-01')
    response = api_client.get('/api/v1/books/')
    assert response.data['count'] == 21
    assert len(response.data['results']) == 20


def test_books_list_has_no_extra_queries(api_client, author, genre, django_assert_num_queries):
    for number in range(5):
        book = Book.objects.create(title=f'Книга {number}', isbn=f'{number:013}', publication_date='2000-01-01')
        book.authors.add(author)
        book.genres.add(genre)
    with django_assert_num_queries(4):
        api_client.get('/api/v1/books/')
