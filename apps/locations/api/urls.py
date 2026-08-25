from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MunicipalityViewSet, LandmarkViewSet

router = DefaultRouter()
router.register(r'municipalities', MunicipalityViewSet, basename='municipality')
router.register(r'landmarks', LandmarkViewSet, basename='landmark')

urlpatterns = [
    path('', include(router.urls)),
]
