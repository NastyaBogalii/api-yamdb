from django.urls import include, path
from rest_framework.routers import DefaultRouter

from users.views import UserViewSet, get_token, signup

app_name = 'users'

v1_router = DefaultRouter()
v1_router.register('users', UserViewSet, basename='users')

auth_urls = [
    path('signup/', signup, name='signup'),
    path('token/', get_token, name='token'),
]

urlpatterns = [
    path('v1/', include(v1_router.urls)),
    path('v1/auth/', include(auth_urls))
]
