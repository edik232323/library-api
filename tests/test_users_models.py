import pytest
from django.db import IntegrityError

from users.models import User


@pytest.mark.django_db
def test_user_str():
    user = User.objects.create_user('edil', 'edil@example.com', 'StrongPass123')
    assert str(user) == 'edil'


@pytest.mark.django_db
def test_user_email_is_unique():
    User.objects.create_user('user1', 'same@example.com', 'StrongPass123')
    with pytest.raises(IntegrityError):
        User.objects.create_user('user2', 'same@example.com', 'StrongPass123')
