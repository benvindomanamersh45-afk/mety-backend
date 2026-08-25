from django.contrib import admin
from .models import Franchise, FranchiseUser

@admin.register(Franchise)
class FranchiseAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'city', 'status', 'commission_rate', 'is_active']
    list_filter = ['status', 'city', 'is_active']
    search_fields = ['name', 'legal_name', 'tax_id', 'email']
    list_editable = ['status', 'commission_rate', 'is_active']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Informações da Empresa', {
            'fields': ('name', 'legal_name', 'tax_id')
        }),
        ('Contato', {
            'fields': ('phone', 'email', 'address', 'city', 'state')
        }),
        ('Configurações', {
            'fields': ('status', 'commission_rate', 'max_drivers', 'max_vehicles', 'is_active')
        }),
        ('Datas', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FranchiseUser)
class FranchiseUserAdmin(admin.ModelAdmin):
    list_display = ['user', 'franchise', 'role', 'is_active']
    list_filter = ['role', 'is_active', 'franchise']
    search_fields = ['user__full_name', 'user__phone']