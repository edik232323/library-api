from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Favorite
from .serializers import FavoriteReadSerializer, FavoriteSerializer


@extend_schema_view(
    get=extend_schema(responses=FavoriteReadSerializer(many=True)),
    post=extend_schema(responses={200: FavoriteReadSerializer, 201: FavoriteReadSerializer}),
    delete=extend_schema(operation_id='favorites_clear', responses={204: None}),
)
class FavoriteListView(generics.ListCreateAPIView):
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Favorite.objects.filter(user=self.request.user)
            .select_related('book')
            .prefetch_related('book__authors', 'book__genres')
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            book=serializer.validated_data['book'],
        )
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(self.get_serializer(favorite).data, status=status_code)

    def delete(self, request, *args, **kwargs):
        Favorite.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FavoriteDeleteView(generics.DestroyAPIView):
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'book_id'

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)
