from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'phone', 'email', 'first_name', 'last_name', 'full_name',
            'user_type', 'is_active', 'is_verified', 'province', 
            'municipality', 'rating', 'total_trips', 'created_at'
        ]
        read_only_fields = ['created_at', 'rating', 'total_trips']
    
    def get_full_name(self, obj):
        return obj.full_name
