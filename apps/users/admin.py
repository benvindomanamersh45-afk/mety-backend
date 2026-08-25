from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('phone', 'full_name', 'email', 'user_type', 'municipality', 'is_active')
    list_filter = ('user_type', 'is_active', 'province', 'municipality')
    search_fields = ('phone', 'email', 'first_name', 'last_name', 'bi_number')
    ordering = ('-date_joined',)
    
    # Campos para visualização/edição
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('phone', 'email', 'password')
        }),
        ('Informações Pessoais', {
            'fields': ('first_name', 'last_name', 'birth_date', 'bi_number', 'nif')
        }),
        ('Localização', {
            'fields': ('province', 'municipality', 'neighborhood')
        }),
        ('Tipo de Usuário', {
            'fields': ('user_type', 'is_verified', 'is_active')
        }),
        ('Estatísticas', {
            'fields': ('total_trips', 'rating'),
            'classes': ('collapse',)
        }),
        ('Permissões', {
            'fields': ('is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Datas', {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    # Campos para criação de NOVO usuário (CORRIGIDO)
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone', 'email', 'first_name', 'last_name', 
                      'user_type', 'municipality', 'password1', 'password2'),
        }),
        ('Informações Opcionais', {
            'classes': ('collapse',),
            'fields': ('bi_number', 'nif', 'birth_date', 'province', 'neighborhood'),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')
    
    # Ações em massa
    actions = ['make_driver', 'make_passenger', 'make_admin', 'activate_users', 'deactivate_users']
    
    def make_driver(self, request, queryset):
        queryset.update(user_type='DRIVER')
        self.message_user(request, f"{queryset.count()} usuários convertidos para MOTORISTA")
    make_driver.short_description = "Converter para MOTORISTA"
    
    def make_passenger(self, request, queryset):
        queryset.update(user_type='PASSENGER')
        self.message_user(request, f"{queryset.count()} usuários convertidos para PASSAGEIRO")
    make_passenger.short_description = "Converter para PASSAGEIRO"
    
    def make_admin(self, request, queryset):
        queryset.update(user_type='ADMIN', is_staff=True)
        self.message_user(request, f"{queryset.count()} usuários convertidos para ADMIN")
    make_admin.short_description = "Converter para ADMIN"
    
    def activate_users(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f"{queryset.count()} usuários ATIVADOS")
    activate_users.short_description = "Ativar usuários"
    
    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f"{queryset.count()} usuários DESATIVADOS")
    deactivate_users.short_description = "Desativar usuários"
    
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Nome Completo'
