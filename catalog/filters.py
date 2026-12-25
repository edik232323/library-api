import django_filters
from rest_framework.filters import OrderingFilter

from .models import Author, Book, Genre


class BookFilter(django_filters.FilterSet):
    authors = django_filters.ModelMultipleChoiceFilter(queryset=Author.objects.all())
    genres = django_filters.ModelMultipleChoiceFilter(queryset=Genre.objects.all())
    published = django_filters.DateFromToRangeFilter(field_name='publication_date')

    class Meta:
        model = Book
        fields = ['authors', 'genres', 'published']


class BookOrderingFilter(OrderingFilter):
    def get_ordering(self, request, queryset, view):
        ordering = super().get_ordering(request, queryset, view)
        if ordering:
            return [*ordering, 'id']
        return ordering
