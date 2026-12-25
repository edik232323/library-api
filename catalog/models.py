
from django.db import models


class Genre(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']

    def __str__(self):
        return self.name


class Author(models.Model):
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    biography = models.TextField('Биография', blank=True)
    date_of_birth = models.DateField('Дата рождения')
    date_of_death = models.DateField('Дата смерти', blank=True, null=True)

    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Book(models.Model):
    title = models.CharField('Название', max_length=255)
    summary = models.TextField('Описание', blank=True)
    isbn = models.CharField('ISBN', max_length=13, unique=True)
    publication_date = models.DateField('Дата публикации')
    authors = models.ManyToManyField(Author, related_name='books', verbose_name='Авторы')
    genres = models.ManyToManyField(Genre, related_name='books', verbose_name='Жанры')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['id']

    def __str__(self):
        return self.title