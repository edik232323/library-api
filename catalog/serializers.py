from rest_framework import serializers

from catalog.models import Author, Book, Genre


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name']


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ['id', 'first_name', 'last_name', 'biography', 'date_of_birth', 'date_of_death']

    def validate(self, attrs):
        date_of_birth = attrs.get('date_of_birth', getattr(self.instance, 'date_of_birth', None))
        date_of_death = attrs.get('date_of_death', getattr(self.instance, 'date_of_death', None))

        if date_of_birth and date_of_death and date_of_death < date_of_birth:
            raise serializers.ValidationError({'date_of_death': 'Дата смерти не может быть раньше даты рождения.'})

        return attrs


class BookReadSerializer(serializers.ModelSerializer):
    authors = AuthorSerializer(many=True)
    genres = GenreSerializer(many=True)

    class Meta:
        model = Book
        fields = ['id', 'title', 'summary', 'isbn', 'authors', 'genres', 'publication_date', 'created_at']


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'summary', 'isbn', 'authors', 'genres', 'publication_date', 'created_at']
        read_only_fields = ['created_at']

    def validate_isbn(self, value):
        if len(value) == 13:
            digits = value
        elif len(value) == 10:
            digits = value[:-1] if value[-1] == 'X' else value
        else:
            raise serializers.ValidationError('ISBN должен состоять из 10 или 13 символов.')

        if not (digits.isascii() and digits.isdigit()):
            raise serializers.ValidationError('ISBN должен состоять из цифр без дефисов.')

        return value

    def to_representation(self, instance):
        return BookReadSerializer(instance).data
