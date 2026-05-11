from rest_framework import serializers
from apps.locations.models import Municipality, Landmark

class MunicipalitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Municipality
        fields = ['id', 'name', 'code', 'latitude', 'longitude', 'is_active']

class LandmarkSerializer(serializers.ModelSerializer):
    municipality_name = serializers.ReadOnlyField(source='municipality.name')
    
    class Meta:
        model = Landmark
        fields = [
            'id', 'name', 'municipality', 'municipality_name',
            'address', 'category', 'latitude', 'longitude', 'is_active'
        ]
