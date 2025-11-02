from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .serializers import SignupSerializer, TokenSerializer


class AuthViewSet(viewsets.ViewSet):
    """
    ViewSet для регистрации и получения JWT-токена.
    """

    @action(methods=['post'], detail=False, url_path='signup')
    def signup(self, request):
        """
        Отправляет confirmation_code на указанный email.
        """
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': 'Код подтверждения отправлен на почту.'},
            status=status.HTTP_200_OK
        )

    @action(methods=['post'], detail=False, url_path='token')
    def token(self, request):
        """
        Проверяет confirmation_code и выдает JWT-токен.
        """
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)
