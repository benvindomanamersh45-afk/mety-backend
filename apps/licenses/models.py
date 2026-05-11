from django.db import models
from django.conf import settings
from django.utils import timezone
import secrets
import string

class License(models.Model):
    """
    Modelo para gerenciar licenças do sistema
    Hierarquia: DEVELOPER > OWNER > FRANCHISE
    """
    STATUS_CHOICES = [
        ('ACTIVE', 'Ativa'),
        ('INACTIVE', 'Inativa'),
        ('EXPIRED', 'Expirada'),
        ('SUSPENDED', 'Suspensa'),
        ('BLOCKED', 'Bloqueada pelo desenvolvedor'),
    ]
    
    TYPE_CHOICES = [
        ('DEVELOPER', 'Desenvolvedor (Controle Total)'),
        ('OWNER', 'Dono da Empresa'),
        ('FRANCHISE', 'Franquia'),
    ]
    
    # Informações básicas
    license_key = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Chave única da licença"
    )
    
    license_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='FRANCHISE'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='INACTIVE'
    )
    
    # Relacionamentos
    franchise = models.OneToOneField(
        'franchises.Franchise',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='license'
    )
    
    # Usuário associado (para OWNER e DEVELOPER)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user_license'
    )
    
    # Datas
    created_at = models.DateTimeField(auto_now_add=True)
    activated_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    # Limites
    max_users = models.IntegerField(default=100)
    max_drivers = models.IntegerField(default=50)
    max_vehicles = models.IntegerField(default=30)
    
    # Controle
    is_active = models.BooleanField(default=False)
    blocked_by_developer = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'mety_licenses'
        verbose_name = 'Licença'
        verbose_name_plural = 'Licenças'
    
    def __str__(self):
        return f"{self.license_key} - {self.get_license_type_display()}"
    
    def generate_key(self):
        """Gera uma chave de licença única"""
        characters = string.ascii_uppercase + string.digits
        prefix = 'DEV' if self.license_type == 'DEVELOPER' else 'OWN' if self.license_type == 'OWNER' else 'FRN'
        return f"METY-{prefix}-{''.join(secrets.choice(characters) for _ in range(16))}"
    
    def is_valid(self):
        """Verifica se a licença é válida"""
        # Se bloqueada pelo desenvolvedor, NUNCA é válida
        if self.blocked_by_developer:
            return False
        
        if not self.is_active:
            return False
        
        if self.status != 'ACTIVE':
            return False
        
        if self.expires_at and self.expires_at < timezone.now():
            self.status = 'EXPIRED'
            self.is_active = False
            self.save()
            return False
        
        return True
    
    def activate(self):
        """Ativa a licença"""
        self.is_active = True
        self.status = 'ACTIVE'
        self.activated_at = timezone.now()
        self.save()
    
    def deactivate(self):
        """Desativa a licença"""
        self.is_active = False
        self.status = 'INACTIVE'
        self.save()
    
    def block_by_developer(self):
        """Bloqueia a licença (apenas desenvolvedor)"""
        self.blocked_by_developer = True
        self.is_active = False
        self.status = 'BLOCKED'
        self.save()
    
    def unblock_by_developer(self):
        """Desbloqueia a licença (apenas desenvolvedor)"""
        self.blocked_by_developer = False
        self.save()


class LicenseHistory(models.Model):
    """
    Histórico de ações nas licenças
    """
    ACTION_CHOICES = [
        ('CREATED', 'Criada'),
        ('ACTIVATED', 'Ativada'),
        ('DEACTIVATED', 'Desativada'),
        ('EXTENDED', 'Estendida'),
        ('BLOCKED', 'Bloqueada pelo desenvolvedor'),
        ('UNBLOCKED', 'Desbloqueada pelo desenvolvedor'),
    ]
    
    license = models.ForeignKey(License, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='license_actions'
    )
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'mety_license_history'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.license.license_key} - {self.action} at {self.created_at}"
