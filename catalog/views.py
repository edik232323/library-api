from django.db.models import OuterRef, Subquery, Value
from django.db.models.functions import Concat
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from .filters import BookFilter, BookOrderingFilter
from .models import Author, Book, Genre
from .serializers import AuthorSerializer, BookReadSerializer, BookSerializer, GenreSerializer


class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    def destroy(self, request, *args, **kwargs):
        author = self.get_object()
        if author.books.exists():
            return Response({'detail': 'Нельзя удалить автора, у которого есть книги.'}, status=status.HTTP_409_CONFLICT)
        return super().destroy(request, *args, **kwargs)


@extend_schema_view(
    list=extend_schema(responses=BookReadSerializer(many=True)),
    retrieve=extend_schema(responses=BookReadSerializer),
    create=extend_schema(responses={201: BookReadSerializer}),
    update=extend_schema(responses=BookReadSerializer),
    partial_update=extend_schema(responses=BookReadSerializer),
)
class BookViewSet(viewsets.ModelViewSet):
    serializer_class = BookSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, BookOrderingFilter]
    filterset_class = BookFilter
    search_fields = ['title', 'authors__last_name']
    ordering_fields = ['publication_date', 'author', 'genre']

    def get_queryset(self):
        first_author = (
            Author.objects.filter(books=OuterRef('pk'))
            .annotate(full_name=Concat('last_name', Value(' '), 'first_name'))
            .order_by('full_name')
            .values('full_name')[:1]
        )
        first_genre = Genre.objects.filter(books=OuterRef('pk')).order_by('name').values('name')[:1]
        return Book.objects.annotate(
            author=Subquery(first_author),
            genre=Subquery(first_genre),
        ).prefetch_related('authors', 'genres')
