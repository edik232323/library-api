from django.conf import settings
from django.db import models

from catalog.models import Book


class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='Пользователь',
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='favorites', verbose_name='Книга')
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Избранная книга'
        verbose_name_plural = 'Избранные книги'
        ordering = ['-created_at', '-id']
        constraints = [
            models.UniqueConstraint(fields=['user', 'book'], name='unique_favorite'),
        ]

    def __str__(self):
        return f'{self.user}: {self.book}'
