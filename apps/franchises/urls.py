from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FranchiseViewSet, franchise_dashboard, franchise_login, franchise_logout,
    create_driver, list_drivers, toggle_driver_status,
    create_vehicle, list_vehicles, toggle_vehicle_status,
    associate_driver_vehicle, dissociate,
    financial_dashboard, financial_trips_list,
    live_status, live_trips, live_stats,
    # ===== NOVAS VIEWS DE APROVAÇÃO =====
    approvals_dashboard, approve_driver, reject_driver,
    approve_vehicle, reject_vehicle,
    # ===== USUÁRIOS DA FRANQUIA =====
    list_franchise_users, create_franchise_user, toggle_franchise_user
)

router = DefaultRouter()
router.register(r'franchises', FranchiseViewSet, basename='franchise')

urlpatterns = [
    path('', include(router.urls)),
    
    # Dashboard
    path('dashboard/', franchise_dashboard, name='franchise_dashboard'),
    path('login/', franchise_login, name='franchise_login'),
    path('logout/', franchise_logout, name='franchise_logout'),
    
    # Status ao vivo
    path('live-status/', live_status, name='franchise_live_status'),
    path('live-trips/', live_trips, name='franchise_live_trips'),
    path('live-stats/', live_stats, name='franchise_live_stats'),
    
    # ===== APROVAÇÕES =====
    path('approvals/', approvals_dashboard, name='franchise_approvals'),
    path('approvals/driver/<int:driver_id>/approve/', approve_driver, name='franchise_approve_driver'),
    path('approvals/driver/<int:driver_id>/reject/', reject_driver, name='franchise_reject_driver'),
    path('approvals/vehicle/<int:vehicle_id>/approve/', approve_vehicle, name='franchise_approve_vehicle'),
    path('approvals/vehicle/<int:vehicle_id>/reject/', reject_vehicle, name='franchise_reject_vehicle'),
    
    # Motoristas
    path('drivers/', list_drivers, name='franchise_drivers'),
    path('drivers/create/', create_driver, name='franchise_create_driver'),
    path('drivers/<int:driver_id>/toggle/', toggle_driver_status, name='franchise_toggle_driver'),
    
    # Veículos
    path('vehicles/', list_vehicles, name='franchise_vehicles'),
    path('vehicles/create/', create_vehicle, name='franchise_create_vehicle'),
    path('vehicles/<int:vehicle_id>/toggle/', toggle_vehicle_status, name='franchise_toggle_vehicle'),
    
    # ===== USUÁRIOS DA FRANQUIA =====
    path('users/', list_franchise_users, name='franchise_users'),
    path('users/create/', create_franchise_user, name='franchise_create_user'),
    path('users/<int:user_id>/toggle/', toggle_franchise_user, name='franchise_toggle_user'),
    
    # Associação
    path('associate/', associate_driver_vehicle, name='franchise_associate'),
    path('dissociate/<int:driver_id>/<int:vehicle_id>/', dissociate, name='franchise_dissociate'),
    
    # Financeiro
    path('financial/', financial_dashboard, name='franchise_financial'),
    path('financial/trips/', financial_trips_list, name='franchise_financial_trips'),
]