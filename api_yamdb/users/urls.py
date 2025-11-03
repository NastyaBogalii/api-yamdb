from django.urls import include, path
from rest_framework.routers import DefaultRouter

from users.views import SignUpViewSet, TokenView, UserViewSet

app_name = 'users'

v1_router = DefaultRouter()
v1_router.register('users', UserViewSet, basename='users')

auth_urls = [
    path('signup/', SignUpViewSet.as_view({'post': 'create'}), name='signup'),
    path('token/', TokenView.as_view(), name='token'),
]

urlpatterns = [
    path('v1/', include(v1_router.urls)),
    path('v1/auth/', include(auth_urls))
]
