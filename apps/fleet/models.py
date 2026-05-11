from django.db import models
from django.conf import settings

class Vehicle(models.Model):
    CATEGORY_CHOICES = [
        ('ECONOMIC', 'Económico'),
        ('COMFORT', 'Conforto'),
        ('PREMIUM', 'Premium'),
    ]
    
    STATUS_CHOICES = [
        ('AVAILABLE', 'Disponível'),
        ('BUSY', 'Ocupado'),
        ('MAINTENANCE', 'Manutenção'),
        ('INACTIVE', 'Inativo'),
    ]
    
    # Informações básicas
    plate_number = models.CharField(
        max_length=20, 
        unique=True,
        help_text="Ex: LD-00-00-AA"
    )
    
    brand = models.CharField(
        max_length=50,
        help_text="Marca do veículo (Toyota, Honda, etc)"
    )
    
    model = models.CharField(
        max_length=50,
        help_text="Modelo (Corolla, Civic, etc)"
    )
    
    year = models.IntegerField(
        help_text="Ano de fabricação"
    )
    
    color = models.CharField(
        max_length=30,
        help_text="Cor predominante"
    )
    
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='ECONOMIC',
        help_text="Categoria do serviço"
    )
    
    # Capacidade
    max_passengers = models.IntegerField(
        default=4,
        help_text="Número máximo de passageiros"
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Veículo ativo no sistema?"
    )
    
    # Motorista associado
    driver = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vehicle',
        help_text="Motorista atual do veículo"
    )
    
    # Franquia associada
    franchise = models.ForeignKey(
        'franchises.Franchise',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vehicles',
        help_text="Franquia proprietária do veículo"
    )
    
    # Documentos angolanos (CORRIGIDOS - sem unique)
    duat_number = models.CharField(
        max_length=50,
        unique=False,
        null=True,
        blank=True,
        help_text="Documento Único Automóvel"
    )
    
    duat_expiry = models.DateField(
        null=True,
        blank=True,
        help_text="Data de validade do DUAT"
    )
    
    insurance_number = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Número da apólice de seguro"
    )
    
    insurance_expiry = models.DateField(
        null=True,
        blank=True,
        help_text="Data de validade do seguro"
    )
    
    # Localização atual
    current_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    
    current_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    
    last_location_update = models.DateTimeField(
        null=True,
        blank=True
    )
    
    # Quilometragem
    current_km = models.IntegerField(
        default=0,
        help_text="Quilometragem atual"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'katokampos_vehicles'
        verbose_name = 'Veículo'
        verbose_name_plural = 'Veículos'
        ordering = ['plate_number']
        indexes = [
            models.Index(fields=['status', 'category']),
            models.Index(fields=['plate_number']),
            models.Index(fields=['franchise', 'status']),
        ]
    
    def __str__(self):
        return f"{self.plate_number} - {self.brand} {self.model} ({self.get_category_display()})"
    
    def is_document_valid(self):
        """Verifica se os documentos estão dentro da validade"""
        from datetime import date
        if not self.duat_expiry or not self.insurance_expiry:
            return False
        today = date.today()
        return (
            self.duat_expiry > today and
            self.insurance_expiry > today
        )
    is_document_valid.boolean = True
    is_document_valid.short_description = 'Documentos OK?'
    
    def get_status_color(self):
        """Retorna cor para o status"""
        colors = {
            'AVAILABLE': 'green',
            'BUSY': 'orange',
            'MAINTENANCE': 'red',
            'INACTIVE': 'gray',
        }
        return colors.get(self.status, 'gray')