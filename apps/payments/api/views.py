from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.payments.models import Payment
from .serializers import PaymentSerializer

class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar pagamentos
    """
    queryset = Payment.objects.all().order_by('-created_at')
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtra pagamentos por usuário"""
        user = self.request.user
        if user.user_type == 'ADMIN':
            return self.queryset
        return self.queryset.filter(passenger=user)
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """
        Confirmar pagamento
        """
        payment = self.get_object()
        
        if payment.status != 'PENDING':
            return Response({'error': 'Pagamento não está pendente'}, 
                           status=status.HTTP_400_BAD_REQUEST)
        
        payment.status = 'PAID'
        payment.paid_at = timezone.now()
        payment.transaction_id = request.data.get('transaction_id', '')
        payment.save()
        
        serializer = self.get_serializer(payment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def refund(self, request, pk=None):
        """
        Reembolsar pagamento
        """
        payment = self.get_object()
        
        if payment.status != 'PAID':
            return Response({'error': 'Apenas pagamentos pagos podem ser reembolsados'}, 
                           status=status.HTTP_400_BAD_REQUEST)
        
        payment.status = 'REFUNDED'
        payment.save()
        
        serializer = self.get_serializer(payment)
        return Response(serializer.data)
