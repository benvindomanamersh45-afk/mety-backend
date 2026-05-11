from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from apps.users.models import User
from apps.trips.models import Trip
from apps.franchises.models import Franchise
from apps.fleet.models import Vehicle


def admin_dashboard(request):
    """
    Dashboard para OWNER e SUPER_ADMIN
    """
    # Qualquer um logado pode ver, mas só mostra dados para OWNER/SUPER_ADMIN
    if not request.user.is_authenticated:
        from django.shortcuts import redirect
        return redirect('/admin/login/')
    
    context = {
        'user': request.user,
    }
    return render(request, 'admin/dashboard.html', context)


def admin_stats(request):
    """
    API de estatísticas
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Não autorizado'}, status=403)
    
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now - timedelta(days=30)
    
    # Franquias
    total_franchises = Franchise.objects.count()
    active_franchises = Franchise.objects.filter(is_active=True, status='ACTIVE').count()
    
    # Usuários
    total_drivers = User.objects.filter(user_type='DRIVER').count()
    active_drivers = User.objects.filter(user_type='DRIVER', is_active=True).count()
    total_passengers = User.objects.filter(user_type='PASSENGER').count()
    total_vehicles = Vehicle.objects.count()
    active_vehicles = Vehicle.objects.filter(is_active=True, status='AVAILABLE').count()
    
    # Viagens
    today_trips = Trip.objects.filter(requested_at__gte=today_start)
    active_trips_count = Trip.objects.filter(status__in=['REQUESTED', 'ACCEPTED', 'ARRIVED', 'STARTED']).count()
    today_completed = today_trips.filter(status='COMPLETED').count()
    today_earnings = sum(float(t.price) for t in today_trips.filter(status='COMPLETED'))
    month_trips = Trip.objects.filter(requested_at__gte=month_start, status='COMPLETED')
    month_earnings = sum(float(t.price) for t in month_trips)
    
    # Últimas viagens
    recent_trips = Trip.objects.all().order_by('-requested_at')[:10]
    recent_data = []
    for t in recent_trips:
        recent_data.append({
            'id': t.id,
            'passenger': t.passenger.full_name if t.passenger else '-',
            'driver': t.driver.full_name if t.driver else '-',
            'franchise': t.franchise.name if t.franchise else '-',
            'category': t.get_category_display(),
            'price': float(t.price),
            'status': t.get_status_display(),
        })
    
    # Franquias
    franchises = Franchise.objects.all().order_by('-created_at')
    franchises_data = []
    for f in franchises:
        drivers_count = User.objects.filter(franchise_profile__franchise=f, user_type='DRIVER').count()
        franchises_data.append({
            'name': f.name,
            'city': f.city,
            'drivers_count': drivers_count,
            'is_active': f.is_active and f.status == 'ACTIVE',
            'commission_rate': float(f.commission_rate),
        })
    
    return JsonResponse({
        'total_franchises': total_franchises,
        'active_franchises': active_franchises,
        'total_drivers': total_drivers,
        'active_drivers': active_drivers,
        'total_passengers': total_passengers,
        'total_vehicles': total_vehicles,
        'active_vehicles': active_vehicles,
        'today_trips': today_trips.count(),
        'today_completed': today_completed,
        'active_trips': active_trips_count,
        'today_earnings': today_earnings,
        'month_trips': month_trips.count(),
        'month_earnings': month_earnings,
        'recent_trips': recent_data,
        'franchises': franchises_data,
    })