from django.urls import path, include
from rest_framework.routers import DefaultRouter
from users.views import AuthViewSet

router = DefaultRouter()
router.register('auth', AuthViewSet, basename='auth')

app_name = 'users'

urlpatterns = [
    path('v1/', include(router.urls)),
]
