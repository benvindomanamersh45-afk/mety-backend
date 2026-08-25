from django.contrib import admin
from .models import Trip

@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('id', 'passenger', 'category', 'status', 'price', 'requested_at')
    list_filter = ('status', 'category')
    search_fields = ('passenger__phone', 'passenger__first_name', 'passenger__last_name')
    
    # Campos que aparecem no formulário de edição
    fieldsets = (
        ('Informações da Viagem', {
            'fields': ('passenger', 'driver', 'category', 'status', 'price')
        }),
        ('Endereços', {
            'fields': ('pickup_address', 'destination_address')
        }),
        ('Coordenadas', {
            'fields': ('pickup_latitude', 'pickup_longitude', 
                      'destination_latitude', 'destination_longitude'),
            'classes': ('collapse',)
        }),
        ('Detalhes', {
            'fields': ('distance_km', 'estimated_duration'),
            'classes': ('collapse',)
        }),
        ('Avaliação', {
            'fields': ('passenger_rating', 'passenger_comment'),
            'classes': ('collapse',)
        }),
    )
    
    # Campos somente leitura (não editáveis)
    readonly_fields = ('requested_at', 'accepted_at', 'arrived_at', 
                       'started_at', 'completed_at', 'created_at', 'updated_at')
    
    # Campos que aparecem no formulário de adição
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('passenger', 'pickup_address', 'destination_address', 
                      'category', 'price'),
        }),
    )
