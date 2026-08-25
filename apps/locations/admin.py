from django.contrib import admin
from .models import Municipality, Landmark

@admin.register(Municipality)
class MunicipalityAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_capital', 'is_active')
    list_filter = ('is_active', 'is_capital')
    search_fields = ('name', 'code')

@admin.register(Landmark)
class LandmarkAdmin(admin.ModelAdmin):
    list_display = ('name', 'municipality', 'category', 'is_active')
    list_filter = ('category', 'is_active', 'municipality')
    search_fields = ('name', 'address')
