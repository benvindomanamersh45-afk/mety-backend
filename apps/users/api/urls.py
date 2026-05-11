from django.urls import path, include
from rest_framework.routers import DefaultRouter
from ..views import update_profile, get_profile, change_password
from .views import UserViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

# URLs adicionais (fora do router)
extra_urls = [
    path('update-profile/', update_profile, name='update-profile'),
    path('get-profile/', get_profile, name='get-profile'),
    path('change-password/', change_password, name='change-password'),
]

urlpatterns = [
    path('', include(router.urls)),
    path('', include(extra_urls)),  # Isso cria URLs diretas como /api/update-profile/
]
