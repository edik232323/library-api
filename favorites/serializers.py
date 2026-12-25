from rest_framework import serializers

from catalog.serializers import BookReadSerializer

from .models import Favorite


class FavoriteReadSerializer(serializers.ModelSerializer):
    book = BookReadSerializer()

    class Meta:
        model = Favorite
        fields = ['book', 'created_at']


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ['book', 'created_at']
        read_only_fields = ['created_at']

    def to_representation(self, instance):
        return FavoriteReadSerializer(instance).data
