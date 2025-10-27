from api.serializers import CommentSerializer, ReviewSerializer
from api.permissions import CommentReviewsPermissions
from rest_framework import viewsets


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    permissions_classes = (CommentReviewsPermissions,)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = (CommentReviewsPermissions,)
