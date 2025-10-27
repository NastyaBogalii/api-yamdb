from rest_framework import serializers
from reviews.models import Comment, Review


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        read_only=True, default=serializers.CurrentUserDefault(),
        slug_field='username'
    )

    class Meta:
        model = Review
        fields = ('id', 'author', 'text', 'score', 'pub_date')

    def validate(self, data):
        title_id = self.context['title_id']
        if self.context['request'].method == 'POST' and Review.objects.filter(
                author=self.context['request'].user,
                title=title_id).exists():
            raise serializers.ValidationError(
                'Нельзя оставлять отзыв на одно произведение дважды'
            )
        return data

    def create(self, validated_data):
        return Review.objects.create(**validated_data)


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        read_only=True, default=serializers.CurrentUserDefault(),
        slug_field='username'
    )

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date', 'review')

    def create(self, validated_data):
        return Comment.objects.create(**validated_data)
