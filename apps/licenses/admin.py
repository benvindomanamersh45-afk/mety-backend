from django.contrib import admin
from .models import License, LicenseHistory

@admin.register(License)
class LicenseAdmin(admin.ModelAdmin):
    list_display = ['license_key', 'license_type', 'status', 'is_active', 'expires_at']
    list_filter = ['license_type', 'status', 'is_active']
    search_fields = ['license_key']
    readonly_fields = ['license_key', 'created_at', 'activated_at']
    
    actions = ['activate_licenses', 'deactivate_licenses']
    
    def activate_licenses(self, request, queryset):
        for license in queryset:
            license.activate()
        self.message_user(request, f"{queryset.count()} licenças ativadas.")
    activate_licenses.short_description = "Ativar licenças selecionadas"
    
    def deactivate_licenses(self, request, queryset):
        for license in queryset:
            license.deactivate()
        self.message_user(request, f"{queryset.count()} licenças desativadas.")
    deactivate_licenses.short_description = "Desativar licenças selecionadas"


@admin.register(LicenseHistory)
class LicenseHistoryAdmin(admin.ModelAdmin):
    list_display = ['license', 'action', 'performed_by', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['license__license_key']
