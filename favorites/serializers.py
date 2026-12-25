from rest_framework import serializers

from catalog.serializers import BookSerializer

from .models import Favorite


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ['book', 'created_at']
        read_only_fields = ['created_at']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['book'] = BookSerializer(instance.book).data
        return data
