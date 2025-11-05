from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from reviews.constants import (
    MAX_VALUE, MIN_VALUE, UNRESOLVED_USERNAME,
    USERNAME_MAX_LENGTH, EMAIL_MAX_LENGTH, CONFIRMATION_CODE_MAX_LENGTH)
from reviews.models import Category, Comment, Genre, Review, Title, User
from reviews.validators import username_validator, validate_year

REPEAT_REVIEW = 'На произведение {title} автора - {author} уже оставлен отзыв.'


class AdminUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name', 'bio', 'role')

        def validate_username(self, username):
            username_validator(username)
            if username == UNRESOLVED_USERNAME:
                raise serializers.ValidationError(
                    f'username не может быть {UNRESOLVED_USERNAME}')
            return username


class UserSerializer(serializers.ModelSerializer):

    class Meta(AdminUserSerializer.Meta):
        read_only_fields = ('role',)


class ConfirmationCodeSerializer(serializers.Serializer):

    username = serializers.RegexField(
        regex=settings.USERNAME_REGEX,
        max_length=USERNAME_MAX_LENGTH,
        required=True
    )
    email = serializers.EmailField(
        max_length=EMAIL_MAX_LENGTH,
        required=True
    )

    def validate_username(self, username):
        username_validator(username)
        if username == UNRESOLVED_USERNAME:
            raise serializers.ValidationError(
                f'username не может быть {UNRESOLVED_USERNAME}')
        return username


class TokenSerializer(serializers.Serializer):
    """Сериализатор получения токена."""
    username = serializers.CharField(
        max_length=USERNAME_MAX_LENGTH,
        required=True
    )
    confirmation_code = serializers.CharField(
        max_length=CONFIRMATION_CODE_MAX_LENGTH,
        required=True
    )

    def validate(self, data):
        user = get_object_or_404(User, username=data['username'])
        if not default_token_generator.check_token(user,
                                                   data['confirmation_code']):
            raise serializers.ValidationError(
                {'confirmation_code': 'Неверный confirmation_code'}
            )
        return data


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ('name', 'slug')


class TitleGetSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    genre = GenreSerializer(many=True, read_only=True)
    rating = serializers.IntegerField(read_only=True)

    class Meta:
        model = Title
        fields = (
            'id', 'name', 'year', 'rating', 'description', 'genre', 'category'
        )
        read_only_fields = fields


class TitlePostSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(
        queryset=Category.objects.all(),
        slug_field='slug'
    )
    genre = serializers.SlugRelatedField(
        queryset=Genre.objects.all(),
        slug_field='slug',
        many=True
    )

    class Meta:
        model = Title
        fields = ('name', 'year', 'description', 'genre', 'category')

    def validate_year(self, value):
        return validate_year(value)

    def to_representation(self, instance):
        return TitleGetSerializer(instance, context=self.context).data


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        read_only=True, default=serializers.CurrentUserDefault(),
        slug_field='username'
    )
    score = serializers.IntegerField(
        min_value=MIN_VALUE, max_value=MAX_VALUE
    )

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')

    def validate(self, data):
        request = self.context['request']
        if (
            request.method == 'POST'
            and Review.objects.filter(
                title=self.context['view'].kwargs['title_id'],
                author=request.user).exists()
        ):
            raise ValidationError(
                REPEAT_REVIEW.format(
                    title=(Title.objects.get(
                        id=self.context['view'].kwargs['title_id'])).name,
                    author=request.user))

        return data


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        read_only=True, default=serializers.CurrentUserDefault(),
        slug_field='username'
    )

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
