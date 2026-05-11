import json
from rest_framework import serializers
from apps.trips.models import Trip

class TripSerializer(serializers.ModelSerializer):
    passenger_name = serializers.SerializerMethodField()
    driver_name = serializers.SerializerMethodField()
    status_display = serializers.SerializerMethodField()
    category_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Trip
        fields = [
            'id', 'passenger', 'passenger_name', 'driver', 'driver_name',
            'pickup_address', 'pickup_reference', 'destination_address',  # pickup_reference adicionado
            'pickup_latitude', 'pickup_longitude',
            'destination_latitude', 'destination_longitude',
            'category', 'category_display', 'status', 'status_display',
            'price', 'distance_km', 'estimated_duration',
            'passenger_rating', 'passenger_comment',
            'requested_at', 'accepted_at', 'arrived_at', 'started_at', 'completed_at'
        ]
        read_only_fields = ['requested_at', 'accepted_at', 'arrived_at', 'started_at', 'completed_at']

    def get_passenger_name(self, obj):
        return obj.passenger.full_name if obj.passenger else None
    
    def get_driver_name(self, obj):
        return obj.driver.full_name if obj.driver else None
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def get_category_display(self, obj):
        return obj.get_category_display()

class CreateTripSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trip
        fields = [
            'pickup_address', 'destination_address',
            'pickup_latitude', 'pickup_longitude',
            'destination_latitude', 'destination_longitude',
            'pickup_reference',  # ← NOVO CAMPO
            'category'
        ]
    
    def validate_category(self, value):
        """
        Validação personalizada para categoria
        """
        print(f"🔍 Validando categoria: {value}")
        valid_categories = ['ECONOMIC', 'COMFORT', 'PREMIUM']
        if value not in valid_categories:
            raise serializers.ValidationError(f"Categoria inválida. Use: {', '.join(valid_categories)}")
        return value
    
    def validate_pickup_latitude(self, value):
        """
        Valida latitude (opcional)
        """
        if value is not None and (value < -90 or value > 90):
            raise serializers.ValidationError("Latitude deve estar entre -90 e 90")
        return value
    
    def validate_pickup_longitude(self, value):
        """
        Valida longitude (opcional)
        """
        if value is not None and (value < -180 or value > 180):
            raise serializers.ValidationError("Longitude deve estar entre -180 e 180")
        return value
    
    def validate_pickup_reference(self, value):
        """
        Valida ponto de referência (opcional)
        """
        if value is not None and len(value) > 255:
            raise serializers.ValidationError("Ponto de referência não pode ter mais de 255 caracteres")
        return value
    
    def validate(self, data):
        """
        Validação geral dos dados
        """
        print("🔍 Validando dados completos:")
        print(json.dumps(data, indent=2, default=str, ensure_ascii=False))
        
        # Verificar campos obrigatórios
        required_fields = ['pickup_address', 'destination_address', 'category']
        for field in required_fields:
            if field not in data:
                raise serializers.ValidationError({field: "Este campo é obrigatório."})
        
        return data
    
    def create(self, validated_data):
        print("🔄 CreateTripSerializer.create() chamado")
        print(f"📦 Dados validados: {validated_data}")
        
        # PEGAR O USUÁRIO DA REQUISIÇÃO
        validated_data['passenger'] = self.context['request'].user
        validated_data['status'] = 'REQUESTED'
        
        # DEFINIR O PREÇO BASEADO NA CATEGORIA
        category = validated_data.get('category', 'ECONOMIC')
        
        # PREÇOS FIXOS (conforme solicitado)
        prices = {
            'ECONOMIC': 2600,
            'COMFORT': 3800,
            'PREMIUM': 6800,
        }
        
        validated_data['price'] = prices.get(category, 1500)
        
        print(f"💰 Preço definido: {validated_data['price']}")
        if 'pickup_reference' in validated_data and validated_data['pickup_reference']:
            print(f"📍 Ponto de referência: {validated_data['pickup_reference']}")
        
        # Criar a viagem
        trip = super().create(validated_data)
        print(f"✅ Viagem criada: ID {trip.id}")
        
        return trip
