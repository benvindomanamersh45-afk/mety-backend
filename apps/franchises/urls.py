from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FranchiseViewSet, franchise_dashboard, franchise_login, franchise_logout,
    create_driver, list_drivers, toggle_driver_status,
    create_vehicle, list_vehicles, toggle_vehicle_status,
    associate_driver_vehicle, dissociate,
    financial_dashboard, financial_trips_list
)

router = DefaultRouter()
router.register(r'franchises', FranchiseViewSet, basename='franchise')

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/', franchise_dashboard, name='franchise_dashboard'),
    path('login/', franchise_login, name='franchise_login'),
    path('logout/', franchise_logout, name='franchise_logout'),
    # URLs para motoristas
    path('drivers/', list_drivers, name='franchise_drivers'),
    path('drivers/create/', create_driver, name='franchise_create_driver'),
    path('drivers/<int:driver_id>/toggle/', toggle_driver_status, name='franchise_toggle_driver'),
    # URLs para veículos
    path('vehicles/', list_vehicles, name='franchise_vehicles'),
    path('vehicles/create/', create_vehicle, name='franchise_create_vehicle'),
    path('vehicles/<int:vehicle_id>/toggle/', toggle_vehicle_status, name='franchise_toggle_vehicle'),
    # URLs para associação
    path('associate/', associate_driver_vehicle, name='franchise_associate'),
    path('dissociate/<int:driver_id>/<int:vehicle_id>/', dissociate, name='franchise_dissociate'),
    # URLs financeiras
    path('financial/', financial_dashboard, name='franchise_financial'),
    path('financial/trips/', financial_trips_list, name='franchise_financial_trips'),
]