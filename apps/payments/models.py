from django.db import models
from django.conf import settings

class Payment(models.Model):
    METHOD_CHOICES = [
        ('CASH', 'Dinheiro'),
        ('UNITEL_MONEY', 'Unitel Money'),
        ('MULTICAIXA', 'Multicaixa'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pendente'),
        ('PAID', 'Pago'),
        ('FAILED', 'Falhou'),
        ('REFUNDED', 'Reembolsado'),
    ]
    
    # Relações
    trip = models.OneToOneField(
        'trips.Trip',
        on_delete=models.CASCADE,
        related_name='payment'
    )
    
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    
    # Detalhes do pagamento
    method = models.CharField(
        max_length=20,
        choices=METHOD_CHOICES,
        default='CASH'
    )
    
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Valor em Kwanzas (Kz)"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )
    
    # Para pagamentos digitais
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="ID da transação (Unitel Money, etc)"
    )
    
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        help_text="Número usado no pagamento digital"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'katokampos_payments'
        verbose_name = 'Pagamento'
        verbose_name_plural = 'Pagamentos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Pagamento #{self.id} - {self.amount} Kz ({self.get_status_display()})"
    
    def mark_as_paid(self):
        """Marca o pagamento como pago"""
        from django.utils import timezone
        self.status = 'PAID'
        self.paid_at = timezone.now()
        self.save()
