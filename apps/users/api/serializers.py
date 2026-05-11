from rest_framework import serializers
from apps.users.models import User

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'phone', 'email', 'first_name', 'last_name', 'full_name',
            'user_type', 'province', 'municipality', 'neighborhood',
            'birth_date', 'rating', 'total_trips', 'is_verified',
            'is_active', 'date_joined'
        ]
        read_only_fields = ['rating', 'total_trips', 'is_verified', 'date_joined']
    
    def get_full_name(self, obj):
        return obj.full_name

class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, style={'input_type': 'password'}, label='Confirmar password')
    
    class Meta:
        model = User
        fields = [
            'phone', 'email', 'first_name', 'last_name', 'password', 'password2',
            'user_type', 'municipality'
        ]
    
    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'As passwords não coincidem'})
        return data
    
    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        
        user = User.objects.create_user(
            **validated_data,
            password=password
        )
        return user

# ===== ADICIONAR ESTE SERIALIZER QUE ESTÁ FALTANDO =====
class UserLoginSerializer(serializers.Serializer):
    """
    Serializer para login de usuário
    """
    phone = serializers.CharField(required=True, help_text="Número de telefone")
    password = serializers.CharField(required=True, style={'input_type': 'password'}, write_only=True)

class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'phone', 'first_name', 'last_name', 'full_name',
            'rating', 'total_trips', 'municipality', 'is_verified'
        ]
