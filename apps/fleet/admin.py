from django.contrib import admin
from .models import Vehicle

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'brand', 'model', 'category', 'status', 'driver', 'is_document_valid')
    list_filter = ('status', 'category', 'brand', 'is_active')
    search_fields = ('plate_number', 'brand', 'model', 'driver__phone')
    readonly_fields = ('created_at', 'updated_at', 'last_location_update')
    
    fieldsets = (
        ('Informações do Veículo', {
            'fields': ('plate_number', 'brand', 'model', 'year', 'color', 'category')
        }),
        ('Status', {
            'fields': ('status', 'is_active', 'max_passengers')
        }),
        ('Motorista', {
            'fields': ('driver',)
        }),
        ('Documentos', {
            'fields': ('duat_number', 'duat_expiry', 'insurance_number', 'insurance_expiry')
        }),
        ('Localização', {
            'fields': ('current_latitude', 'current_longitude', 'last_location_update')
        }),
        ('Quilometragem', {
            'fields': ('current_km',)
        }),
    )
