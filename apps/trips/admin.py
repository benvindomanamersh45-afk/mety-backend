from django.contrib import admin
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Trip
from apps.franchises.models import Franchise


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('id', 'passenger', 'driver', 'franchise', 'category', 'status_display', 'price_display', 'requested_at')
    list_filter = ('status', 'category', 'franchise')
    search_fields = ('passenger__phone', 'passenger__first_name', 'driver__phone', 'franchise__name')
    date_hierarchy = 'requested_at'

    fieldsets = (
        ('Informações da Viagem', {
            'fields': ('passenger', 'driver', 'vehicle', 'franchise', 'category', 'status', 'price')
        }),
        ('Endereços', {
            'fields': ('pickup_address', 'pickup_reference', 'destination_address')
        }),
        ('Coordenadas', {
            'fields': ('pickup_latitude', 'pickup_longitude', 'destination_latitude', 'destination_longitude'),
            'classes': ('collapse',)
        }),
        ('Avaliação', {
            'fields': ('passenger_rating', 'passenger_comment'),
            'classes': ('collapse',)
        }),
        ('Datas', {
            'fields': ('requested_at', 'accepted_at', 'started_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('requested_at', 'accepted_at', 'arrived_at', 'started_at', 'completed_at', 'created_at', 'updated_at')

    def price_display(self, obj):
        return f"{float(obj.price):,.2f} Kz"
    price_display.short_description = '💰 Preço'
    price_display.admin_order_field = 'price'

    def status_display(self, obj):
        icons = {
            'REQUESTED': '🔵',
            'ACCEPTED': '🟣',
            'ARRIVED': '🔷',
            'STARTED': '🟡',
            'COMPLETED': '🟢',
            'CANCELLED': '🔴',
        }
        return f"{icons.get(obj.status, '')} {obj.get_status_display()}"
    status_display.short_description = '📌 Status'

    actions = ['mark_completed', 'mark_cancelled', 'financial_summary']

    def mark_completed(self, request, queryset):
        queryset.update(status='COMPLETED', completed_at=timezone.now())
        self.message_user(request, f"✅ {queryset.count()} viagens marcadas como CONCLUÍDAS")
    mark_completed.short_description = "✅ Marcar como CONCLUÍDA"

    def mark_cancelled(self, request, queryset):
        queryset.update(status='CANCELLED')
        self.message_user(request, f"❌ {queryset.count()} viagens marcadas como CANCELADAS")
    mark_cancelled.short_description = "❌ Marcar como CANCELADA"

    def financial_summary(self, request, queryset):
        total = queryset.aggregate(trips=Count('id'), earnings=Sum('price'))
        completed = queryset.filter(status='COMPLETED').aggregate(trips=Count('id'), earnings=Sum('price'))
        self.message_user(request, f"💰 {total['trips']} viagens | Total: {total['earnings'] or 0:,.2f} Kz | Concluídas: {completed['trips']} ({completed['earnings'] or 0:,.2f} Kz)")
    financial_summary.short_description = "💰 Resumo financeiro"

    # ============================================
    # ===== PAINEL FINANCEIRO (SUPER_ADMIN/OWNER) =====
    # ============================================
    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        
        # Só mostrar para SUPER_ADMIN e OWNER
        if request.user.is_superuser or request.user.user_type in ['ADMIN', 'OWNER']:
            now = timezone.now()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            week_start = now - timedelta(days=7)
            month_start = now - timedelta(days=30)
            
            # Estatísticas gerais
            all_trips = Trip.objects.all()
            today_trips = all_trips.filter(requested_at__gte=today_start)
            week_trips = all_trips.filter(requested_at__gte=week_start)
            month_trips = all_trips.filter(requested_at__gte=month_start)
            
            extra_context['show_financial'] = True
            extra_context['today_count'] = today_trips.count()
            extra_context['today_earnings'] = sum(float(t.price) for t in today_trips.filter(status='COMPLETED'))
            extra_context['today_active'] = today_trips.filter(status__in=['REQUESTED', 'ACCEPTED', 'STARTED']).count()
            
            extra_context['week_count'] = week_trips.count()
            extra_context['week_earnings'] = sum(float(t.price) for t in week_trips.filter(status='COMPLETED'))
            
            extra_context['month_count'] = month_trips.count()
            extra_context['month_earnings'] = sum(float(t.price) for t in month_trips.filter(status='COMPLETED'))
            
            extra_context['total_completed'] = all_trips.filter(status='COMPLETED').count()
            extra_context['total_earnings'] = sum(float(t.price) for t in all_trips.filter(status='COMPLETED'))
            extra_context['active_now'] = all_trips.filter(status__in=['REQUESTED', 'ACCEPTED', 'STARTED']).count()
            
            # Ganhos por categoria
            for cat in ['ECONOMIC', 'COMFORT', 'PREMIUM']:
                cat_trips = today_trips.filter(category=cat, status='COMPLETED')
                extra_context[f'{cat.lower()}_count'] = cat_trips.count()
                extra_context[f'{cat.lower()}_earnings'] = sum(float(t.price) for t in cat_trips)
            
            # Ganhos por franquia
            franchises_data = []
            for f in Franchise.objects.filter(is_active=True):
                f_all = all_trips.filter(franchise=f, status='COMPLETED')
                f_today = f_all.filter(completed_at__gte=today_start)
                f_week = f_all.filter(completed_at__gte=week_start)
                f_month = f_all.filter(completed_at__gte=month_start)
                f_active = all_trips.filter(franchise=f, status__in=['REQUESTED', 'ACCEPTED', 'STARTED'])
                franchises_data.append({
                    'name': f.name,
                    'city': f.city,
                    'commission': float(f.commission_rate),
                    'total_earnings': sum(float(t.price) for t in f_all),
                    'total_count': f_all.count(),
                    'today_earnings': sum(float(t.price) for t in f_today),
                    'today_count': f_today.count(),
                    'week_earnings': sum(float(t.price) for t in f_week),
                    'month_earnings': sum(float(t.price) for t in f_month),
                    'active_count': f_active.count(),
                })
            extra_context['franchises_data'] = franchises_data
            
            # Total de comissão das franquias
            extra_context['total_commission'] = sum(f['total_earnings'] * f['commission'] / 100 for f in franchises_data)
        
        return super().changelist_view(request, extra_context=extra_context)