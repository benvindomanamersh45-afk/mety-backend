from django.db import models
from django.conf import settings
from django.utils import timezone

class Trip(models.Model):
    STATUS_CHOICES = [
        ('REQUESTED', 'Solicitada'),
        ('ACCEPTED', 'Aceita'),
        ('ARRIVED', 'Motorista chegou'),
        ('STARTED', 'Viagem iniciada'),
        ('COMPLETED', 'Concluída'),
        ('CANCELLED', 'Cancelada'),
    ]
    
    CATEGORY_CHOICES = [
        ('ECONOMIC', 'Económico'),
        ('COMFORT', 'Conforto'),
        ('PREMIUM', 'Premium'),
    ]
    
    # Relações
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='passenger_trips'
    )
    
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='driver_trips'
    )
    
    # ===== CAMPO: Veículo associado à viagem =====
    vehicle = models.ForeignKey(
        'fleet.Vehicle',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='trips',
        help_text="Veículo utilizado nesta viagem"
    )
    
    # ===== NOVO CAMPO: Franquia associada à viagem =====
    franchise = models.ForeignKey(
        'franchises.Franchise',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='trips',
        help_text="Franquia responsável pela viagem"
    )
    
    # Localização
    pickup_address = models.CharField(max_length=255)
    pickup_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    pickup_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # ===== NOVO CAMPO: Ponto de Referência =====
    pickup_reference = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="Ponto de referência para facilitar localização (ex: próximo ao mercado, igreja, etc)"
    )
    
    destination_address = models.CharField(max_length=255)
    destination_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    destination_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Detalhes da viagem
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='ECONOMIC'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='REQUESTED'
    )
    
    # Preço fixo (em Kz)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1500.00
    )
    
    # Distância e tempo (opcional)
    distance_km = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    estimated_duration = models.IntegerField(null=True, blank=True)  # em minutos
    
    # Tempos importantes
    requested_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    arrived_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Avaliação
    passenger_rating = models.IntegerField(null=True, blank=True)
    passenger_comment = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'katokampos_trips'
        verbose_name = 'Viagem'
        verbose_name_plural = 'Viagens'
        ordering = ['-requested_at']
        indexes = [
            models.Index(fields=['status', 'requested_at']),
            models.Index(fields=['passenger', 'requested_at']),
            models.Index(fields=['franchise', 'status']),  # NOVO ÍNDICE
        ]
    
    def __str__(self):
        return f"Viagem #{self.id} - {self.passenger.phone} ({self.get_status_display()})"
    
    def get_total_price(self):
        """Calcula preço total (pode incluir taxas futuras)"""
        return self.price
    
    def is_active(self):
        """Verifica se a viagem está ativa"""
        return self.status in ['REQUESTED', 'ACCEPTED', 'ARRIVED', 'STARTED']
    
    # ===== MÉTODOS PARA HORA LOCAL (ANGOLA) =====
    
    def get_local_requested_at(self):
        if self.requested_at:
            local_tz = timezone.get_current_timezone()
            return self.requested_at.astimezone(local_tz)
        return None
    
    def get_local_accepted_at(self):
        if self.accepted_at:
            local_tz = timezone.get_current_timezone()
            return self.accepted_at.astimezone(local_tz)
        return None
    
    def get_local_started_at(self):
        if self.started_at:
            local_tz = timezone.get_current_timezone()
            return self.started_at.astimezone(local_tz)
        return None
    
    def get_local_completed_at(self):
        if self.completed_at:
            local_tz = timezone.get_current_timezone()
            return self.completed_at.astimezone(local_tz)
        return None
    
    def get_formatted_local_requested_at(self):
        local_time = self.get_local_requested_at()
        if local_time:
            return local_time.strftime('%d/%m/%Y %H:%M')
        return '-'
    
    def get_formatted_local_accepted_at(self):
        local_time = self.get_local_accepted_at()
        if local_time:
            return local_time.strftime('%d/%m/%Y %H:%M')
        return '-'
    
    def get_formatted_local_completed_at(self):
        local_time = self.get_local_completed_at()
        if local_time:
            return local_time.strftime('%d/%m/%Y %H:%M')
        return '-'
    
    @property
    def local_requested_at(self):
        return self.get_formatted_local_requested_at()
    
    @property
    def local_accepted_at(self):
        return self.get_formatted_local_accepted_at()
    
    @property
    def local_completed_at(self):
        return self.get_formatted_local_completed_at()
