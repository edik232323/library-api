from datetime import date

import pytest

from catalog.models import Author, Book, Genre

URL = '/api/v1/books/'


@pytest.fixture
def books(db):
    abramov = Author.objects.create(first_name='Фёдор', last_name='Абрамов', date_of_birth=date(1920, 2, 29))
    bulgakov = Author.objects.create(first_name='Михаил', last_name='Булгаков', date_of_birth=date(1891, 5, 15))
    volkov = Author.objects.create(first_name='Александр', last_name='Волков', date_of_birth=date(1891, 7, 14))

    drama = Genre.objects.create(name='Драма')
    novel = Genre.objects.create(name='Роман')
    fairy_tale = Genre.objects.create(name='Сказка')

    first = Book.objects.create(title='Мастер и Маргарита', isbn='0000000000001', publication_date=date(1967, 1, 1))
    first.authors.set([bulgakov])
    first.genres.set([novel])

    second = Book.objects.create(title='Волшебник', isbn='0000000000002', publication_date=date(1939, 1, 1))
    second.authors.set([volkov])
    second.genres.set([fairy_tale])

    third = Book.objects.create(title='Братья и сёстры', isbn='0000000000003', publication_date=date(1958, 1, 1))
    third.authors.set([abramov, volkov])
    third.genres.set([drama, novel])

    return [first, second, third]


def get_titles(client, params):
    response = client.get(URL, params)
    assert response.status_code == 200
    titles = [book['title'] for book in response.data['results']]
    assert response.data['count'] == len(titles)
    return titles


def test_filter_by_author(api_client, books):
    author = Author.objects.get(last_name='Булгаков')
    assert get_titles(api_client, {'authors': author.id}) == ['Мастер и Маргарита']


def test_filter_by_genre(api_client, books):
    genre = Genre.objects.get(name='Роман')
    assert get_titles(api_client, {'genres': genre.id}) == ['Мастер и Маргарита', 'Братья и сёстры']


def test_filter_by_two_authors_without_duplicates(api_client, books):
    ids = list(Author.objects.filter(last_name__in=['Абрамов', 'Волков']).values_list('id', flat=True))
    assert get_titles(api_client, {'authors': ids}) == ['Волшебник', 'Братья и сёстры']


def test_filter_by_two_genres_without_duplicates(api_client, books):
    ids = list(Genre.objects.filter(name__in=['Драма', 'Роман']).values_list('id', flat=True))
    assert get_titles(api_client, {'genres': ids}) == ['Мастер и Маргарита', 'Братья и сёстры']


def test_filter_by_publication_date(api_client, books):
    assert get_titles(api_client, {'published_after': '1958-01-01'}) == ['Мастер и Маргарита', 'Братья и сёстры']
    assert get_titles(api_client, {'published_before': '1958-01-01'}) == ['Волшебник', 'Братья и сёстры']
    params = {'published_after': '1950-01-01', 'published_before': '1960-01-01'}
    assert get_titles(api_client, params) == ['Братья и сёстры']


def test_all_filters_together(api_client, books):
    params = {
        'authors': Author.objects.get(last_name='Волков').id,
        'genres': Genre.objects.get(name='Роман').id,
        'published_after': '1950-01-01',
        'search': 'сёстры',
        'ordering': '-author',
    }
    assert get_titles(api_client, params) == ['Братья и сёстры']


@pytest.mark.parametrize('params', [
    {'published_after': 'вчера'},
    {'authors': 999},
    {'genres': 'abc'},
])
def test_wrong_filter_returns_400(api_client, books, params):
    assert api_client.get(URL, params).status_code == 400


def test_search_by_title(api_client, books):
    assert get_titles(api_client, {'search': 'маргар'}) == ['Мастер и Маргарита']


def test_search_by_author_last_name(api_client, books):
    assert get_titles(api_client, {'search': 'волков'}) == ['Волшебник', 'Братья и сёстры']


def test_search_by_two_matching_authors_without_duplicates(api_client, books):
    assert get_titles(api_client, {'search': 'ов'}) == ['Мастер и Маргарита', 'Волшебник', 'Братья и сёстры']


def test_search_without_results(api_client, books):
    assert get_titles(api_client, {'search': 'нет такой книги'}) == []


@pytest.mark.parametrize('ordering, titles', [
    ('publication_date', ['Волшебник', 'Братья и сёстры', 'Мастер и Маргарита']),
    ('-publication_date', ['Мастер и Маргарита', 'Братья и сёстры', 'Волшебник']),
    ('author', ['Братья и сёстры', 'Мастер и Маргарита', 'Волшебник']),
    ('-author', ['Волшебник', 'Мастер и Маргарита', 'Братья и сёстры']),
    ('genre', ['Братья и сёстры', 'Мастер и Маргарита', 'Волшебник']),
    ('-genre', ['Волшебник', 'Мастер и Маргарита', 'Братья и сёстры']),
])
def test_ordering(api_client, books, ordering, titles):
    assert get_titles(api_client, {'ordering': ordering}) == titles


@pytest.mark.parametrize('ordering', ['publication_date', '-publication_date', 'author', 'genre'])
def test_equal_books_are_ordered_by_id(api_client, author, genre, ordering):
    for number in range(5):
        book = Book.objects.create(title=f'Книга {number}', isbn=f'{number:013}', publication_date=date(2000, 1, 1))
        book.authors.add(author)
        book.genres.add(genre)
    assert get_titles(api_client, {'ordering': ordering}) == [f'Книга {number}' for number in range(5)]
