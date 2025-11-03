from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from users.serializers import SignupSerializer, TokenSerializer


class AuthViewSet(viewsets.ViewSet):
    @action(methods=['post'], detail=False, url_path='signup')
    def signup(self, request):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': 'Код подтверждения отправлен на почту.'},
            status=status.HTTP_200_OK
        )

    @action(methods=['post'], detail=False, url_path='token')
    def token(self, request):
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)
