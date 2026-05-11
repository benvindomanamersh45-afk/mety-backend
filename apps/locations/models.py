from django.db import models

class Municipality(models.Model):
    """Municípios da Lunda Sul atendidos pela Katokampos"""
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Nome do município"
    )
    
    code = models.CharField(
        max_length=10,
        unique=True,
        help_text="Código do município (SAU, CAS, MUA)"
    )
    
    is_capital = models.BooleanField(
        default=False,
        help_text="É a capital da província?"
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Município atendido pela Katokampos?"
    )
    
    population = models.IntegerField(
        null=True,
        blank=True,
        help_text="População aproximada"
    )
    
    area_km2 = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Área em km²"
    )
    
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'katokampos_municipalities'
        verbose_name = 'Município'
        verbose_name_plural = 'Municípios'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class Landmark(models.Model):
    """Pontos de referência pré-cadastrados (mercados, igrejas, escolas, hospitais)"""
    
    CATEGORY_CHOICES = [
        ('MARKET', 'Mercado'),
        ('CHURCH', 'Igreja'),
        ('SCHOOL', 'Escola/Universidade'),
        ('HOSPITAL', 'Hospital'),
        ('BANK', 'Banco'),
        ('GOVERNMENT', 'Repartição Pública'),
        ('HOTEL', 'Hotel'),
        ('AIRPORT', 'Aeroporto'),
        ('OTHER', 'Outro'),
    ]
    
    name = models.CharField(
        max_length=200,
        help_text="Nome do ponto de referência"
    )
    
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='OTHER'
    )
    
    municipality = models.ForeignKey(
        Municipality,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='landmarks'
    )
    
    address = models.CharField(
        max_length=255,
        blank=True,
        help_text="Endereço completo (opcional)"
    )
    
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text="Latitude do ponto de referência"
    )
    
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text="Longitude do ponto de referência"
    )
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'mety_landmarks'
        verbose_name = 'Ponto de Referência'
        verbose_name_plural = 'Pontos de Referência'
        ordering = ['name']
        indexes = [
            models.Index(fields=['category', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"