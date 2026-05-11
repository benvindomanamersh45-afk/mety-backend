from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
import uuid
import json
from .models import Franchise, FranchiseUser
from .serializers import (
    FranchiseSerializer,
    FranchiseUserSerializer,
    FranchiseDashboardSerializer
)
from apps.users.models import User
from apps.fleet.models import Vehicle
from apps.trips.models import Trip


class FranchiseViewSet(viewsets.ModelViewSet):
    queryset = Franchise.objects.all().order_by('-created_at')
    serializer_class = FranchiseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'SUPER_ADMIN':
            return self.queryset
        if user.user_type == 'OWNER':
            return self.queryset
        if hasattr(user, 'franchise_profile'):
            return self.queryset.filter(id=user.franchise_profile.franchise.id)
        return self.queryset.none()

    @action(detail=False, methods=['get'])
    def my_franchise(self, request):
        user = request.user
        if not hasattr(user, 'franchise_profile'):
            return Response({'error': 'Usuário não está associado a nenhuma franquia'}, status=status.HTTP_400_BAD_REQUEST)
        franchise = user.franchise_profile.franchise
        serializer = self.get_serializer(franchise)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        user = request.user
        if not hasattr(user, 'franchise_profile'):
            return Response({'error': 'Usuário não está associado a nenhuma franquia'}, status=status.HTTP_400_BAD_REQUEST)
        franchise = user.franchise_profile.franchise
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = now - timedelta(days=7)
        month_start = now - timedelta(days=30)
        today_trips = Trip.objects.filter(franchise=franchise, status='COMPLETED', completed_at__gte=today_start)
        week_trips = Trip.objects.filter(franchise=franchise, status='COMPLETED', completed_at__gte=week_start)
        month_trips = Trip.objects.filter(franchise=franchise, status='COMPLETED', completed_at__gte=month_start)
        today_earnings = sum(float(t.price) for t in today_trips)
        week_earnings = sum(float(t.price) for t in week_trips)
        month_earnings = sum(float(t.price) for t in month_trips)
        license = franchise.license if hasattr(franchise, 'license') else None
        license_status = 'ACTIVE' if license and license.is_valid() else 'INACTIVE'
        license_expires_at = license.expires_at if license else None
        data = {
            'franchise': franchise,
            'today_trips': today_trips.count(),
            'today_earnings': today_earnings,
            'week_trips': week_trips.count(),
            'week_earnings': week_earnings,
            'month_trips': month_trips.count(),
            'month_earnings': month_earnings,
            'license_expires_at': license_expires_at,
            'license_status': license_status,
        }
        serializer = FranchiseDashboardSerializer(data)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def my_drivers(self, request):
        try:
            user = request.user
            if not hasattr(user, 'franchise_profile'):
                return Response([], status=status.HTTP_200_OK)
            franchise = user.franchise_profile.franchise
            drivers = User.objects.filter(franchise_profile__franchise=franchise, user_type='DRIVER')
            drivers_data = []
            for driver in drivers:
                has_vehicle = hasattr(driver, 'vehicle') and driver.vehicle is not None
                vehicle_info = None
                if has_vehicle:
                    vehicle_info = {'id': driver.vehicle.id, 'plate_number': driver.vehicle.plate_number, 'brand': driver.vehicle.brand, 'model': driver.vehicle.model}
                drivers_data.append({
                    'id': driver.id, 'phone': driver.phone, 'full_name': driver.full_name,
                    'email': driver.email if driver.email else '', 'is_active': driver.is_active,
                    'rating': float(driver.rating) if driver.rating else 0,
                    'total_trips': driver.total_trips if driver.total_trips else 0,
                    'has_vehicle': has_vehicle, 'vehicle': vehicle_info
                })
            return Response(drivers_data)
        except Exception as e:
            print(f"ERRO em my_drivers: {str(e)}")
            return Response([], status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def my_vehicles(self, request):
        try:
            user = request.user
            if not hasattr(user, 'franchise_profile'):
                return Response([], status=status.HTTP_200_OK)
            franchise = user.franchise_profile.franchise
            vehicles = Vehicle.objects.filter(franchise=franchise).order_by('-created_at')
            vehicles_data = []
            for v in vehicles:
                has_driver = v.driver is not None
                driver_info = None
                if has_driver:
                    driver_info = {'id': v.driver.id, 'full_name': v.driver.full_name, 'phone': v.driver.phone}
                vehicles_data.append({
                    'id': v.id, 'plate_number': v.plate_number, 'brand': v.brand,
                    'model': v.model, 'year': v.year, 'color': v.color,
                    'category': v.category, 'status': v.status, 'is_active': v.is_active,
                    'has_driver': has_driver, 'driver': driver_info
                })
            return Response(vehicles_data)
        except Exception as e:
            print(f"ERRO em my_vehicles: {str(e)}")
            return Response([], status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def my_trips(self, request):
        try:
            user = request.user
            if not hasattr(user, 'franchise_profile'):
                return Response([], status=status.HTTP_200_OK)
            franchise = user.franchise_profile.franchise
            trips = Trip.objects.filter(franchise=franchise).order_by('-created_at')[:50]
            trips_data = []
            for t in trips:
                trips_data.append({
                    'id': t.id,
                    'passenger_name': t.passenger.full_name if t.passenger else None,
                    'pickup_address': t.pickup_address[:50] if t.pickup_address else '',
                    'destination_address': t.destination_address[:50] if t.destination_address else '',
                    'category': t.category, 'status': t.status, 'price': float(t.price),
                    'requested_at': t.requested_at.strftime('%d/%m/%Y %H:%M') if t.requested_at else '-',
                })
            return Response(trips_data)
        except Exception as e:
            print(f"ERRO em my_trips: {str(e)}")
            return Response([], status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def block(self, request, pk=None):
        franchise = self.get_object()
        if request.user.user_type not in ['OWNER', 'SUPER_ADMIN']:
            return Response({'error': 'Sem permissão'}, status=status.HTTP_403_FORBIDDEN)
        franchise.block_by_developer()
        return Response({'message': f'Franquia {franchise.name} bloqueada', 'franchise_id': franchise.id, 'status': franchise.status})

    @action(detail=True, methods=['post'])
    def unblock(self, request, pk=None):
        franchise = self.get_object()
        if request.user.user_type not in ['OWNER', 'SUPER_ADMIN']:
            return Response({'error': 'Sem permissão'}, status=status.HTTP_403_FORBIDDEN)
        franchise.unblock_by_developer()
        return Response({'message': f'Franquia {franchise.name} desbloqueada', 'franchise_id': franchise.id, 'status': franchise.status})

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        franchise = self.get_object()
        return Response({
            'id': franchise.id, 'name': franchise.name,
            'is_blocked': franchise.is_blocked(), 'blocked_by_developer': franchise.blocked_by_developer,
            'status': franchise.status, 'is_active': franchise.is_active,
            'drivers_count': franchise.get_active_drivers_count()
        })


# ===== VIEWS PARA O PAINEL WEB =====

def franchise_login(request):
    if request.method == 'POST':
        phone = request.POST.get('username')
        password = request.POST.get('password')
        try:
            user = User.objects.get(phone=phone)
            user = authenticate(request, username=user.phone, password=password)
            if user is not None:
                if hasattr(user, 'franchise_profile') and user.franchise_profile.is_active:
                    auth_login(request, user)
                    return redirect('franchise_dashboard')
                else:
                    return render(request, 'franchise/login.html', {'error': 'Usuário não tem permissão de franqueado.'})
            else:
                return render(request, 'franchise/login.html', {'error': 'Telefone ou senha inválidos.'})
        except User.DoesNotExist:
            return render(request, 'franchise/login.html', {'error': 'Telefone ou senha inválidos.'})
    return render(request, 'franchise/login.html')


def franchise_logout(request):
    auth_logout(request)
    return redirect('franchise_login')


@login_required
def franchise_dashboard(request):
    if not hasattr(request.user, 'franchise_profile'):
        return render(request, 'franchise/error.html', {'error': 'Você não está associado a nenhuma franquia.'})
    franchise = request.user.franchise_profile.franchise
    if franchise.is_blocked():
        return render(request, 'franchise/blocked.html', {'franchise': franchise})
    context = {'franchise': franchise, 'user': request.user}
    return render(request, 'franchise/dashboard.html', context)


# ===== CRUD MOTORISTAS (COM APROVAÇÃO) =====

@login_required
def create_driver(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Você não está associado a nenhuma franquia.')
        return redirect('franchise_dashboard')

    franchise = request.user.franchise_profile.franchise
    user_role = request.user.franchise_profile

    current_drivers = User.objects.filter(franchise_profile__franchise=franchise, user_type='DRIVER').count()
    if current_drivers >= franchise.max_drivers:
        messages.error(request, f'Limite de motoristas atingido. Máximo: {franchise.max_drivers}')
        return redirect('franchise_dashboard')

    available_vehicles = Vehicle.objects.filter(franchise=franchise, driver__isnull=True, is_active=True, status='AVAILABLE')

    if request.method == 'POST':
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        vehicle_id = request.POST.get('vehicle_id')

        if not all([phone, first_name, last_name, password]):
            messages.error(request, 'Preencha todos os campos obrigatórios.')
            return render(request, 'franchise/create_driver.html', {'franchise': franchise, 'available_vehicles': available_vehicles})

        if User.objects.filter(phone=phone).exists():
            messages.error(request, 'Telefone já cadastrado.')
            return render(request, 'franchise/create_driver.html', {'franchise': franchise, 'available_vehicles': available_vehicles})

        try:
            needs_approval = not user_role.can_create_without_approval()
            initial_status = 'PENDING' if needs_approval else 'APPROVED'
            initial_active = not needs_approval

            driver = User.objects.create_user(
                phone=phone, email=email, first_name=first_name,
                last_name=last_name, password=password, user_type='DRIVER',
                is_active=initial_active
            )

            FranchiseUser.objects.create(
                user=driver, franchise=franchise, role='DRIVER',
                is_active=initial_active, approval_status=initial_status
            )

            if vehicle_id and not needs_approval:
                vehicle = Vehicle.objects.get(id=vehicle_id)
                vehicle.driver = driver
                vehicle.status = 'BUSY'
                vehicle.save()
                messages.success(request, f'Motorista {first_name} {last_name} cadastrado e associado ao veículo {vehicle.plate_number}!')
            elif needs_approval:
                messages.success(request, f'Motorista {first_name} {last_name} cadastrado! Aguardando aprovação do ADMIN.')
            else:
                messages.success(request, f'Motorista {first_name} {last_name} cadastrado com sucesso!')

            return redirect('franchise_drivers')

        except Exception as e:
            messages.error(request, f'Erro ao cadastrar motorista: {str(e)}')

    return render(request, 'franchise/create_driver.html', {'franchise': franchise, 'available_vehicles': available_vehicles})


@login_required
def list_drivers(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Você não está associado a nenhuma franquia.')
        return redirect('franchise_dashboard')
    franchise = request.user.franchise_profile.franchise
    drivers = User.objects.filter(franchise_profile__franchise=franchise, user_type='DRIVER').order_by('-date_joined')
    return render(request, 'franchise/drivers_list.html', {'franchise': franchise, 'drivers': drivers})


@login_required
def toggle_driver_status(request, driver_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise = request.user.franchise_profile.franchise
    driver = get_object_or_404(User, id=driver_id, user_type='DRIVER')
    if not hasattr(driver, 'franchise_profile') or driver.franchise_profile.franchise.id != franchise.id:
        messages.error(request, 'Motorista não pertence à sua franquia.')
        return redirect('franchise_drivers')
    if driver.is_active and hasattr(driver, 'vehicle') and driver.vehicle:
        vehicle = driver.vehicle
        vehicle.driver = None
        vehicle.status = 'AVAILABLE'
        vehicle.save()
        messages.info(request, f'Veículo {vehicle.plate_number} foi desassociado.')
    driver.is_active = not driver.is_active
    driver.save()
    status_text = 'ativado' if driver.is_active else 'desativado'
    messages.success(request, f'Motorista {driver.full_name} {status_text} com sucesso!')
    return redirect('franchise_drivers')


# ===== CRUD VEÍCULOS =====

@login_required
def create_vehicle(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Você não está associado a nenhuma franquia.')
        return redirect('franchise_dashboard')

    franchise = request.user.franchise_profile.franchise
    current_vehicles = Vehicle.objects.filter(franchise=franchise).count()
    if current_vehicles >= franchise.max_vehicles:
        messages.error(request, f'Limite de veículos atingido. Máximo: {franchise.max_vehicles}')
        return redirect('franchise_dashboard')

    available_drivers = User.objects.filter(franchise_profile__franchise=franchise, user_type='DRIVER', vehicle__isnull=True, is_active=True)

    if request.method == 'POST':
        plate_number = request.POST.get('plate_number')
        brand = request.POST.get('brand')
        model = request.POST.get('model')
        year = request.POST.get('year')
        color = request.POST.get('color')
        category = request.POST.get('category')
        driver_id = request.POST.get('driver_id')

        if not all([plate_number, brand, model, year, color, category]):
            messages.error(request, 'Preencha todos os campos obrigatórios.')
            return render(request, 'franchise/create_vehicle.html', {'franchise': franchise, 'available_drivers': available_drivers})

        if Vehicle.objects.filter(plate_number=plate_number).exists():
            messages.error(request, 'Placa já cadastrada.')
            return render(request, 'franchise/create_vehicle.html', {'franchise': franchise, 'available_drivers': available_drivers})

        try:
            unique_id = uuid.uuid4().hex[:8]
            vehicle = Vehicle.objects.create(
                plate_number=plate_number, brand=brand, model=model, year=year,
                color=color, category=category, franchise=franchise,
                status='AVAILABLE', is_active=True,
                duat_number=f'PENDENTE_{unique_id}',
                duat_expiry=timezone.now().date() + timedelta(days=365),
                insurance_number=f'PENDENTE_{unique_id}',
                insurance_expiry=timezone.now().date() + timedelta(days=365)
            )
            if driver_id:
                driver = User.objects.get(id=driver_id)
                vehicle.driver = driver
                vehicle.status = 'BUSY'
                vehicle.save()
                messages.success(request, f'Veículo {plate_number} cadastrado e associado ao motorista {driver.full_name}!')
            else:
                messages.success(request, f'Veículo {plate_number} cadastrado com sucesso!')
            return redirect('franchise_vehicles')
        except Exception as e:
            messages.error(request, f'Erro ao cadastrar veículo: {str(e)}')

    return render(request, 'franchise/create_vehicle.html', {'franchise': franchise, 'available_drivers': available_drivers})


@login_required
def list_vehicles(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise = request.user.franchise_profile.franchise
    vehicles = Vehicle.objects.filter(franchise=franchise).order_by('-created_at')
    return render(request, 'franchise/vehicles_list.html', {'franchise': franchise, 'vehicles': vehicles})


@login_required
def toggle_vehicle_status(request, vehicle_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise = request.user.franchise_profile.franchise
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    if vehicle.franchise.id != franchise.id:
        messages.error(request, 'Veículo não pertence à sua franquia.')
        return redirect('franchise_vehicles')
    if vehicle.is_active and vehicle.driver:
        driver = vehicle.driver
        driver.is_active = False
        driver.save()
        messages.info(request, f'Motorista {driver.full_name} foi desativado junto com o veículo.')
    vehicle.is_active = not vehicle.is_active
    vehicle.status = 'AVAILABLE' if vehicle.is_active else 'INACTIVE'
    if not vehicle.is_active and vehicle.driver:
        vehicle.driver = None
    vehicle.save()
    status_text = 'ativado' if vehicle.is_active else 'desativado'
    messages.success(request, f'Veículo {vehicle.plate_number} {status_text} com sucesso!')
    return redirect('franchise_vehicles')


# ===== ASSOCIAÇÃO =====

@login_required
def associate_driver_vehicle(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise = request.user.franchise_profile.franchise
    drivers_without_vehicle = User.objects.filter(franchise_profile__franchise=franchise, user_type='DRIVER', vehicle__isnull=True, is_active=True)
    vehicles_without_driver = Vehicle.objects.filter(franchise=franchise, driver__isnull=True, is_active=True, status='AVAILABLE')
    if request.method == 'POST':
        driver_id = request.POST.get('driver_id')
        vehicle_id = request.POST.get('vehicle_id')
        if driver_id and vehicle_id:
            driver = get_object_or_404(User, id=driver_id)
            vehicle = get_object_or_404(Vehicle, id=vehicle_id)
            if driver.franchise_profile.franchise.id != franchise.id:
                messages.error(request, 'Motorista não pertence à sua franquia.')
            elif vehicle.franchise.id != franchise.id:
                messages.error(request, 'Veículo não pertence à sua franquia.')
            else:
                vehicle.driver = driver
                vehicle.status = 'BUSY'
                vehicle.save()
                messages.success(request, f'Motorista {driver.full_name} associado ao veículo {vehicle.plate_number}!')
        else:
            messages.error(request, 'Selecione um motorista e um veículo.')
        return redirect('franchise_associate')
    return render(request, 'franchise/associate.html', {'franchise': franchise, 'drivers_without_vehicle': drivers_without_vehicle, 'vehicles_without_driver': vehicles_without_driver})


@login_required
def dissociate(request, driver_id, vehicle_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    driver = get_object_or_404(User, id=driver_id, user_type='DRIVER')
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    if vehicle.driver == driver:
        vehicle.driver = None
        vehicle.status = 'AVAILABLE'
        vehicle.save()
        messages.success(request, f'Associação removida com sucesso!')
    else:
        messages.error(request, 'Associação não encontrada.')
    return redirect('franchise_associate')


# ===== VIEWS FINANCEIRAS =====

@login_required
def financial_dashboard(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_view_financial():
        messages.error(request, 'Apenas ADMIN e OWNER podem ver o financeiro.')
        return redirect('franchise_dashboard')
    franchise = franchise_profile.franchise
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = now - timedelta(days=7)
    month_start = now - timedelta(days=30)
    trips = Trip.objects.filter(franchise=franchise, status='COMPLETED')
    total_trips = trips.count()
    total_earnings = sum(float(t.price) for t in trips) if trips else 0
    today_trips = trips.filter(completed_at__gte=today_start)
    today_earnings = sum(float(t.price) for t in today_trips) if today_trips else 0
    week_trips = trips.filter(completed_at__gte=week_start)
    week_earnings = sum(float(t.price) for t in week_trips) if week_trips else 0
    month_trips = trips.filter(completed_at__gte=month_start)
    month_earnings = sum(float(t.price) for t in month_trips) if month_trips else 0
    monthly_data = []
    max_earnings = 0
    for i in range(5, -1, -1):
        month_date = now - timedelta(days=30 * i)
        month_start_date = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if i == 0:
            month_end_date = now
        else:
            next_month = month_date.replace(day=28) + timedelta(days=4)
            month_end_date = next_month.replace(day=1, hour=23, minute=59, second=59)
        month_trips = trips.filter(completed_at__gte=month_start_date, completed_at__lte=month_end_date)
        month_earnings = sum(float(t.price) for t in month_trips) if month_trips else 0
        monthly_data.append({'month': month_date.strftime('%b'), 'earnings': month_earnings, 'trips': month_trips.count()})
        if month_earnings > max_earnings:
            max_earnings = month_earnings
    context = {
        'franchise': franchise, 'total_trips': total_trips, 'total_earnings': total_earnings,
        'today_earnings': today_earnings, 'week_earnings': week_earnings, 'month_earnings': month_earnings,
        'today_trips': today_trips.count(), 'week_trips': week_trips.count(), 'month_trips': month_trips.count(),
        'monthly_data': monthly_data, 'commission_rate': franchise.commission_rate, 'max_earnings': max_earnings,
    }
    return render(request, 'franchise/financial.html', context)


@login_required
def financial_trips_list(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise = request.user.franchise_profile.franchise
    period = request.GET.get('period', 'all')
    now = timezone.now()
    if period == 'today':
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        trips = Trip.objects.filter(franchise=franchise, status='COMPLETED', completed_at__gte=start_date)
    elif period == 'week':
        start_date = now - timedelta(days=7)
        trips = Trip.objects.filter(franchise=franchise, status='COMPLETED', completed_at__gte=start_date)
    elif period == 'month':
        start_date = now - timedelta(days=30)
        trips = Trip.objects.filter(franchise=franchise, status='COMPLETED', completed_at__gte=start_date)
    else:
        trips = Trip.objects.filter(franchise=franchise, status='COMPLETED')
    trips = trips.order_by('-completed_at')
    total_earnings = sum(float(t.price) for t in trips) if trips else 0
    commission_amount = total_earnings * (float(franchise.commission_rate) / 100)
    franchise_net = total_earnings - commission_amount
    context = {
        'franchise': franchise, 'trips': trips, 'period': period,
        'total_earnings': total_earnings, 'commission_rate': franchise.commission_rate,
        'commission_amount': commission_amount, 'franchise_net': franchise_net, 'total_trips': trips.count(),
    }
    return render(request, 'franchise/financial_trips.html', context)


# ===== STATUS AO VIVO =====

@login_required
def live_status(request):
    if not hasattr(request.user, 'franchise_profile'):
        return JsonResponse({'error': 'Não autorizado'}, status=403)
    franchise = request.user.franchise_profile.franchise
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    active_drivers = User.objects.filter(franchise_profile__franchise=franchise, user_type='DRIVER', is_active=True, vehicle__isnull=False, vehicle__status='BUSY').count()
    total_drivers = User.objects.filter(franchise_profile__franchise=franchise, user_type='DRIVER', is_active=True).count()
    total_vehicles = Vehicle.objects.filter(franchise=franchise, is_active=True).count()
    available_vehicles = Vehicle.objects.filter(franchise=franchise, is_active=True, status='AVAILABLE').count()
    today_trips = Trip.objects.filter(franchise=franchise, requested_at__gte=today_start)
    today_completed = today_trips.filter(status='COMPLETED').count()
    today_earnings = sum(float(t.price) for t in today_trips.filter(status='COMPLETED'))
    active_trips = Trip.objects.filter(franchise=franchise, status__in=['REQUESTED', 'ACCEPTED', 'ARRIVED', 'STARTED']).count()
    data = {
        'status': 'online', 'franchise_name': franchise.name,
        'active_drivers': active_drivers, 'total_drivers': total_drivers,
        'total_vehicles': total_vehicles, 'available_vehicles': available_vehicles,
        'today_completed': today_completed, 'today_earnings': today_earnings,
        'active_trips': active_trips, 'total_trips_today': today_trips.count(),
        'updated_at': now.strftime('%H:%M:%S'),
    }
    return JsonResponse(data)


@login_required
def live_trips(request):
    if not hasattr(request.user, 'franchise_profile'):
        return JsonResponse({'error': 'Não autorizado'}, status=403)
    franchise = request.user.franchise_profile.franchise
    active_trips = Trip.objects.filter(franchise=franchise, status__in=['REQUESTED', 'ACCEPTED', 'ARRIVED', 'STARTED']).order_by('-requested_at')[:10]
    active_data = []
    for t in active_trips:
        active_data.append({
            'id': t.id, 'passenger_name': t.passenger.full_name if t.passenger else 'Desconhecido',
            'driver_name': t.driver.full_name if t.driver else 'Aguardando',
            'pickup_address': t.pickup_address[:40] if t.pickup_address else '',
            'destination_address': t.destination_address[:40] if t.destination_address else '',
            'category': t.get_category_display(), 'status': t.status,
            'status_display': t.get_status_display(), 'price': float(t.price),
            'requested_at': t.requested_at.strftime('%H:%M') if t.requested_at else '-',
        })
    recent_trips = Trip.objects.filter(franchise=franchise, status='COMPLETED').order_by('-completed_at')[:5]
    recent_data = []
    for t in recent_trips:
        recent_data.append({
            'id': t.id, 'passenger_name': t.passenger.full_name if t.passenger else 'Desconhecido',
            'driver_name': t.driver.full_name if t.driver else '-',
            'category': t.get_category_display(), 'price': float(t.price),
            'completed_at': t.completed_at.strftime('%H:%M') if t.completed_at else '-',
        })
    data = {'active_trips': active_data, 'active_count': len(active_data), 'recent_trips': recent_data, 'recent_count': len(recent_data)}
    return JsonResponse(data)


@login_required
def live_stats(request):
    if not hasattr(request.user, 'franchise_profile'):
        return JsonResponse({'error': 'Não autorizado'}, status=403)
    franchise = request.user.franchise_profile.franchise
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_trips = Trip.objects.filter(franchise=franchise, status='COMPLETED', completed_at__gte=today_start)
    data = {
        'economic': {'count': today_trips.filter(category='ECONOMIC').count(), 'earnings': sum(float(t.price) for t in today_trips.filter(category='ECONOMIC'))},
        'comfort': {'count': today_trips.filter(category='COMFORT').count(), 'earnings': sum(float(t.price) for t in today_trips.filter(category='COMFORT'))},
        'premium': {'count': today_trips.filter(category='PREMIUM').count(), 'earnings': sum(float(t.price) for t in today_trips.filter(category='PREMIUM'))},
        'total_trips': today_trips.count(), 'total_earnings': sum(float(t.price) for t in today_trips),
    }
    return JsonResponse(data)


# ============================================
# ===== SISTEMA DE APROVAÇÕES =====
# ============================================

@login_required
def approvals_dashboard(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Você não está associado a nenhuma franquia.')
        return redirect('franchise_dashboard')
    
    franchise_profile = request.user.franchise_profile
    
    if not franchise_profile.can_approve():
        messages.error(request, 'Você não tem permissão para acessar aprovações.')
        return redirect('franchise_dashboard')
    
    franchise = franchise_profile.franchise
    
    pending_drivers = User.objects.filter(
        franchise_profile__franchise=franchise,
        user_type='DRIVER',
        franchise_profile__approval_status='PENDING'
    ).order_by('-franchise_profile__created_at')
    
    pending_vehicles = []
    
    context = {
        'franchise': franchise,
        'user_role': franchise_profile.role,
        'pending_drivers': pending_drivers,
        'pending_vehicles': pending_vehicles,
        'pending_drivers_count': pending_drivers.count(),
        'pending_vehicles_count': 0,
    }
    
    return render(request, 'franchise/approvals.html', context)


@login_required
def approve_driver(request, driver_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_approve():
        messages.error(request, 'Apenas ADMIN e OWNER podem aprovar.')
        return redirect('franchise_approvals')
    driver = get_object_or_404(User, id=driver_id, user_type='DRIVER')
    if hasattr(driver, 'franchise_profile') and driver.franchise_profile.is_pending():
        driver.franchise_profile.approve(request.user)
        messages.success(request, f'Motorista {driver.full_name} aprovado com sucesso!')
    else:
        messages.error(request, 'Motorista não está pendente de aprovação.')
    return redirect('franchise_approvals')


@login_required
def reject_driver(request, driver_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_approve():
        messages.error(request, 'Apenas ADMIN e OWNER podem rejeitar.')
        return redirect('franchise_approvals')
    driver = get_object_or_404(User, id=driver_id, user_type='DRIVER')
    reason = request.GET.get('reason', 'Cadastro não atende aos requisitos.')
    if hasattr(driver, 'franchise_profile') and driver.franchise_profile.is_pending():
        driver.franchise_profile.reject(request.user, reason)
        messages.success(request, f'Motorista {driver.full_name} rejeitado.')
    else:
        messages.error(request, 'Motorista não está pendente de aprovação.')
    return redirect('franchise_approvals')


@login_required
def approve_vehicle(request, vehicle_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_approve():
        messages.error(request, 'Apenas ADMIN e OWNER podem aprovar.')
        return redirect('franchise_approvals')
    messages.info(request, 'Funcionalidade de aprovação de veículos será implementada em breve.')
    return redirect('franchise_approvals')


@login_required
def reject_vehicle(request, vehicle_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_approve():
        messages.error(request, 'Apenas ADMIN e OWNER podem rejeitar.')
        return redirect('franchise_approvals')
    messages.info(request, 'Funcionalidade de rejeição de veículos será implementada em breve.')
    return redirect('franchise_approvals')


# ============================================
# ===== GERENCIAR USUÁRIOS DA FRANQUIA =====
# ============================================

@login_required
def list_franchise_users(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_approve():
        messages.error(request, 'Apenas ADMIN e OWNER podem gerenciar usuários.')
        return redirect('franchise_dashboard')
    franchise = franchise_profile.franchise
    users = FranchiseUser.objects.filter(franchise=franchise).exclude(role='DRIVER').order_by('-created_at')
    return render(request, 'franchise/users_list.html', {'franchise': franchise, 'franchise_users': users, 'user_role': franchise_profile.role})


@login_required
def create_franchise_user(request):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_approve():
        messages.error(request, 'Apenas ADMIN e OWNER podem criar usuários.')
        return redirect('franchise_dashboard')
    franchise = franchise_profile.franchise
    if request.method == 'POST':
        phone = request.POST.get('phone')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        role = request.POST.get('role', 'VIEWER')
        if not all([phone, first_name, last_name, password]):
            messages.error(request, 'Preencha todos os campos.')
            return render(request, 'franchise/create_user.html', {'franchise': franchise})
        if User.objects.filter(phone=phone).exists():
            messages.error(request, 'Telefone já cadastrado.')
            return render(request, 'franchise/create_user.html', {'franchise': franchise})
        try:
            user = User.objects.create_user(phone=phone, first_name=first_name, last_name=last_name, password=password, user_type='PASSENGER', is_active=True)
            FranchiseUser.objects.create(user=user, franchise=franchise, role=role, is_active=True, approval_status='APPROVED')
            messages.success(request, f'Usuário {first_name} ({role}) cadastrado com sucesso!')
            return redirect('franchise_users')
        except Exception as e:
            messages.error(request, f'Erro: {str(e)}')
    return render(request, 'franchise/create_user.html', {'franchise': franchise})


@login_required
def toggle_franchise_user(request, user_id):
    if not hasattr(request.user, 'franchise_profile'):
        messages.error(request, 'Sem permissão.')
        return redirect('franchise_dashboard')
    franchise_profile = request.user.franchise_profile
    if not franchise_profile.can_approve():
        messages.error(request, 'Apenas ADMIN e OWNER.')
        return redirect('franchise_users')
    franchise_user = get_object_or_404(FranchiseUser, id=user_id)
    if franchise_user.franchise != franchise_profile.franchise:
        messages.error(request, 'Usuário não pertence à sua franquia.')
        return redirect('franchise_users')
    franchise_user.is_active = not franchise_user.is_active
    franchise_user.user.is_active = franchise_user.is_active
    franchise_user.user.save()
    franchise_user.save()
    status_text = 'ativado' if franchise_user.is_active else 'desativado'
    messages.success(request, f'Usuário {franchise_user.user.full_name} {status_text}.')
    return redirect('franchise_users')