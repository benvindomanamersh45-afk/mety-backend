from rest_framework import serializers
from .models import Franchise, FranchiseUser


class FranchiseSerializer(serializers.ModelSerializer):
    total_earnings = serializers.SerializerMethodField()
    active_drivers = serializers.SerializerMethodField()
    active_vehicles = serializers.SerializerMethodField()
    is_blocked = serializers.SerializerMethodField()
    
    class Meta:
        model = Franchise
        fields = [
            'id', 'name', 'legal_name', 'tax_id', 'phone', 'email',
            'address', 'city', 'state', 'status', 'commission_rate',
            'created_at', 'max_drivers', 'max_vehicles', 'is_active',
            'total_earnings', 'active_drivers', 'active_vehicles',
            'blocked_by_developer', 'is_blocked'
        ]
        read_only_fields = ['created_at']
    
    def get_total_earnings(self, obj):
        return obj.get_total_earnings()
    
    def get_active_drivers(self, obj):
        return obj.get_active_drivers_count()
    
    def get_active_vehicles(self, obj):
        return obj.get_active_vehicles_count()
    
    def get_is_blocked(self, obj):
        return obj.is_blocked()


class FranchiseUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = FranchiseUser
        fields = ['id', 'user', 'franchise', 'role', 'is_active']


class FranchiseDashboardSerializer(serializers.Serializer):
    franchise = FranchiseSerializer()
    today_trips = serializers.IntegerField()
    today_earnings = serializers.DecimalField(max_digits=10, decimal_places=2)
    week_trips = serializers.IntegerField()
    week_earnings = serializers.DecimalField(max_digits=10, decimal_places=2)
    month_trips = serializers.IntegerField()
    month_earnings = serializers.DecimalField(max_digits=10, decimal_places=2)
    license_expires_at = serializers.DateTimeField()
    license_status = serializers.CharField()
