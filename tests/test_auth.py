import pytest

from users.models import User

REGISTER_URL = '/api/v1/auth/register/'
LOGIN_URL = '/api/v1/auth/login/'
REFRESH_URL = '/api/v1/auth/refresh/'
LOGOUT_URL = '/api/v1/auth/logout/'

pytestmark = pytest.mark.django_db


@pytest.fixture
def register_data():
    return {
        'username': 'newuser',
        'email': 'new@example.com',
        'password': 'StrongPass123',
    }


@pytest.fixture
def tokens(api_client, user):
    response = api_client.post(LOGIN_URL, {'username': 'reader', 'password': 'StrongPass123'})
    return response.data


def test_register_returns_201_without_password(api_client, register_data):
    response = api_client.post(REGISTER_URL, register_data)
    assert response.status_code == 201
    assert response.data['username'] == 'newuser'
    assert 'password' not in response.data
    assert User.objects.get(username='newuser').check_password('StrongPass123')


def test_register_duplicate_email_returns_400(api_client, user, register_data):
    register_data['email'] = 'READER@example.com'
    response = api_client.post(REGISTER_URL, register_data)
    assert response.status_code == 400
    assert 'email' in response.data


def test_register_without_email_returns_400(api_client, register_data):
    del register_data['email']
    response = api_client.post(REGISTER_URL, register_data)
    assert response.status_code == 400
    assert 'email' in response.data


@pytest.mark.parametrize('password', ['123', 'password', 'newuser1'])
def test_register_weak_password_returns_400(api_client, register_data, password):
    register_data['password'] = password
    response = api_client.post(REGISTER_URL, register_data)
    assert response.status_code == 400
    assert 'password' in response.data


def test_register_ignores_is_staff_and_is_superuser(api_client, register_data):
    register_data['is_staff'] = True
    register_data['is_superuser'] = True
    response = api_client.post(REGISTER_URL, register_data)
    new_user = User.objects.get(username='newuser')
    assert response.status_code == 201
    assert new_user.is_staff is False
    assert new_user.is_superuser is False


def test_login_returns_access_and_refresh(tokens):
    assert 'access' in tokens
    assert 'refresh' in tokens


def test_login_with_wrong_password_returns_401(api_client, user):
    response = api_client.post(LOGIN_URL, {'username': 'reader', 'password': 'wrong'})
    assert response.status_code == 401


def test_refresh_returns_new_tokens(api_client, tokens):
    response = api_client.post(REFRESH_URL, {'refresh': tokens['refresh']})
    assert response.status_code == 200
    assert 'access' in response.data
    assert response.data['refresh'] != tokens['refresh']


def test_rotated_refresh_cannot_be_reused(api_client, tokens):
    api_client.post(REFRESH_URL, {'refresh': tokens['refresh']})
    response = api_client.post(REFRESH_URL, {'refresh': tokens['refresh']})
    assert response.status_code == 401


def test_refresh_after_logout_returns_401(api_client, tokens):
    response = api_client.post(LOGOUT_URL, {'refresh': tokens['refresh']})
    assert response.status_code == 200
    response = api_client.post(REFRESH_URL, {'refresh': tokens['refresh']})
    assert response.status_code == 401


def test_sixth_login_in_minute_returns_429(api_client, user):
    data = {'username': 'reader', 'password': 'wrong'}
    for _ in range(5):
        assert api_client.post(LOGIN_URL, data).status_code == 401
    assert api_client.post(LOGIN_URL, data).status_code == 429


def test_sixth_register_in_minute_returns_429(api_client):
    for _ in range(5):
        assert api_client.post(REGISTER_URL, {}).status_code == 400
    assert api_client.post(REGISTER_URL, {}).status_code == 429


def test_access_token_allows_to_create_author(api_client, tokens):
    data = {'first_name': 'Иван', 'last_name': 'Петров', 'date_of_birth': '1980-05-01'}
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens["access"]}')
    response = api_client.post('/api/v1/authors/', data)
    assert response.status_code == 201


def test_wrong_access_token_returns_401(api_client):
    api_client.credentials(HTTP_AUTHORIZATION='Bearer wrong')
    response = api_client.post('/api/v1/authors/', {})
    assert response.status_code == 401


def test_login_limit_ignores_fake_ip(api_client, user):
    data = {'username': 'reader', 'password': 'wrong'}
    for number in range(5):
        response = api_client.post(LOGIN_URL, data, HTTP_X_FORWARDED_FOR=f'203.0.113.{number}')
        assert response.status_code == 401
    response = api_client.post(LOGIN_URL, data, HTTP_X_FORWARDED_FOR='203.0.113.100')
    assert response.status_code == 429
