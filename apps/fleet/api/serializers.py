from rest_framework import serializers
from apps.fleet.models import Vehicle

class VehicleSerializer(serializers.ModelSerializer):
    driver_name = serializers.ReadOnlyField(source='driver.full_name')
    status_color = serializers.ReadOnlyField()
    documents_valid = serializers.ReadOnlyField()
    
    class Meta:
        model = Vehicle
        fields = [
            'id', 'plate_number', 'brand', 'model', 'year', 'color',
            'category', 'status', 'max_passengers', 'driver', 'driver_name',
            'current_latitude', 'current_longitude', 'status_color',
            'documents_valid', 'is_active'
        ]

class VehicleListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = [
            'id', 'plate_number', 'brand', 'model', 'category',
            'status', 'driver', 'current_latitude', 'current_longitude'
        ]
