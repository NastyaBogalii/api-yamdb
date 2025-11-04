from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from api_yamdb.settings import MAX_VALUE, MIN_VALUE, REPEAT_REVIEW
from reviews.models import Category, Comment, Genre, Review, Title, User
from reviews.validators import username_validator, validate_year


class AdminUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name', 'bio', 'role')

        def validate_username(self, username):
            username_validator(username)
            if username == settings.UNRESOLVED_USERNAME:
                raise serializers.ValidationError(
                    f'username не может быть {settings.UNRESOLVED_USERNAME}')
            return username


class UserSerializer(serializers.ModelSerializer):

    class Meta(AdminUserSerializer.Meta):
        read_only_fields = ('role',)


class ConfirmationCodeSerializer(serializers.Serializer):

    username = serializers.RegexField(
        regex=settings.USERNAME_REGEX,
        max_length=settings.USERNAME_MAX_LENGTH,
        required=True
    )
    email = serializers.EmailField(
        max_length=settings.EMAIL_MAX_LENGTH,
        required=True
    )

    def validate_username(self, username):
        username_validator(username)
        if username == settings.UNRESOLVED_USERNAME:
            raise serializers.ValidationError(
                f'username не может быть {settings.UNRESOLVED_USERNAME}')
        return username


class TokenSerializer(serializers.Serializer):
    """Сериализатор получения токена."""
    username = serializers.CharField(
        max_length=settings.USERNAME_MAX_LENGTH,
        required=True
    )
    confirmation_code = serializers.CharField(
        max_length=settings.CONFIRMATION_CODE_MAX_LENGTH,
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
        validate_year(value)
        return value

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
        author = request.user
        title = self.context['view'].kwargs['title_id']
        if (
            request.method == 'POST'
            and Review.objects.filter(
                title=title,
                author=author).exists()
        ):
            raise ValidationError(
                REPEAT_REVIEW.format(
                    title=title,
                    author=author))

        return data


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        read_only=True, default=serializers.CurrentUserDefault(),
        slug_field='username'
    )

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
