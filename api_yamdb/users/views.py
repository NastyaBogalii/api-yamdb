import random
from django.contrib.auth.tokens import default_token_generator
from django.conf import settings
from rest_framework import filters, mixins, permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.tokens import AccessToken

from api.permissions import IsAdminOrSuperuserPermission
from users.models import User
from users.serializers import (
    AdminUserSerializer,
    ConfirmationCodeSerializer,
    TokenSerializer,
    UserSerializer
)
from users.utils import send_email_with_verification_code


class CreateDestroyViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet
):
    pass


class UserViewSet(viewsets.ModelViewSet):
    """
    Полный CRUD для пользователей.
    Доступ только для админов и суперпользователей.
    """
    queryset = User.objects.all()
    serializer_class = AdminUserSerializer  # Для админов
    permission_classes = (IsAdminOrSuperuserPermission,)
    lookup_field = 'username'
    filter_backends = (filters.SearchFilter,)
    search_fields = ('username',)
    http_method_names = ('get', 'post', 'patch', 'delete')

    @action(
        detail=False,
        url_path=settings.UNRESOLVED_USERNAME,
        methods=['GET', 'PATCH'],
        permission_classes=[permissions.IsAuthenticated],
    )
    def me(self, request):
        user = request.user
        if request.method != 'PATCH':
            serializer = UserSerializer(user)
            return Response(serializer.data, status=status.HTTP_200_OK)
        serializer = UserSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def signup(request):
    serializer = ConfirmationCodeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    username = serializer.validated_data['username']
    email = serializer.validated_data['email']
    conflict_user = User.objects.filter(
        email=email).exclude(username=username).first()
    if conflict_user:
        return Response(
            {'email': 'Этот email уже зарегистрирован другим пользователем.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    existing_user = User.objects.filter(username=username).first()
    if existing_user and existing_user.email != email:
        return Response(
            {'username': 'Этот username уже зарегистрирован другим email.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    user, created = User.objects.get_or_create(
        username=username,
        defaults={'email': email}
    )
    confirmation_code = f'{random.randint(1000, 999999):06}'
    user.confirmation_code = confirmation_code
    user.save(update_fields=['confirmation_code', 'email'])
    send_email_with_verification_code(
        email=user.email,
        confirmation_code=confirmation_code
    )
    return Response(
        {'username': user.username, 'email': user.email},
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def get_token(request):
    """Выдача JWT по имени пользователя и коду подтверждения."""
    serializer = TokenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = get_object_or_404(User, username=request.data.get('username'))
    if not default_token_generator.check_token(
        user, request.data['confirmation_code']
    ):
        raise ValidationError({'confirmation_code': 'Неверный код подтверждения'})
    return Response(
        {'token': str(AccessToken.for_user(user))},
        status=status.HTTP_200_OK
    )
