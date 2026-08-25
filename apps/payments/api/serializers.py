from rest_framework import serializers
from apps.payments.models import Payment

class PaymentSerializer(serializers.ModelSerializer):
    passenger_name = serializers.ReadOnlyField(source='passenger.full_name')
    trip_info = serializers.ReadOnlyField(source='trip.id')
    
    class Meta:
        model = Payment
        fields = [
            'id', 'trip', 'trip_info', 'passenger', 'passenger_name',
            'method', 'amount', 'status', 'transaction_id',
            'phone_number', 'created_at', 'paid_at'
        ]
        read_only_fields = ['created_at', 'paid_at']
