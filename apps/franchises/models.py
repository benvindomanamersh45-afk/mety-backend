from django.db import models
from django.conf import settings
from django.utils import timezone

class Franchise(models.Model):
    """
    Modelo para gerenciar franquias
    O Dono controla as franquias, o Desenvolvedor controla tudo
    """
    STATUS_CHOICES = [
        ('ACTIVE', 'Ativa'),
        ('INACTIVE', 'Inativa'),
        ('SUSPENDED', 'Suspensa'),
        ('TRIAL', 'Trial'),
        ('BLOCKED', 'Bloqueada pelo desenvolvedor'),
    ]

    # Informações da empresa
    name = models.CharField(max_length=200, help_text="Nome da empresa")
    legal_name = models.CharField(max_length=200, help_text="Razão social")
    tax_id = models.CharField(max_length=50, unique=True, help_text="CNPJ/NIF")

    # Contato
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=50)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='TRIAL')

    # Comissões
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=15.00,
        help_text="Percentual que a franquia recebe por corrida (%)"
    )

    # Datas
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Limites
    max_drivers = models.IntegerField(default=50)
    max_vehicles = models.IntegerField(default=30)

    # Responsáveis
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='owned_franchises'
    )

    # Controle (apenas desenvolvedor pode alterar)
    is_active = models.BooleanField(default=True)
    blocked_by_developer = models.BooleanField(default=False)

    class Meta:
        db_table = 'mety_franchises'
        verbose_name = 'Franquia'
        verbose_name_plural = 'Franquias'

    def __str__(self):
        return f"{self.name} - {self.city}"

    def block_by_developer(self):
        self.blocked_by_developer = True
        self.status = 'BLOCKED'
        self.is_active = False
        self.save()

    def unblock_by_developer(self):
        self.blocked_by_developer = False
        self.status = 'ACTIVE'
        self.is_active = True
        self.save()

    def is_blocked(self):
        return self.blocked_by_developer or self.status == 'BLOCKED' or not self.is_active

    def get_total_earnings(self):
        from apps.trips.models import Trip
        trips = Trip.objects.filter(franchise=self, status='COMPLETED')
        total = sum(float(trip.price) for trip in trips)
        return total

    def get_active_drivers_count(self):
        from apps.users.models import User
        return User.objects.filter(
            franchise_profile__franchise=self,
            user_type='DRIVER',
            is_active=True,
            franchise_profile__approval_status='APPROVED'
        ).count()

    def get_active_vehicles_count(self):
        from apps.fleet.models import Vehicle
        return Vehicle.objects.filter(
            franchise=self,
            is_active=True,
            status='AVAILABLE'
        ).count()
    
    def get_pending_drivers_count(self):
        from apps.users.models import User
        return User.objects.filter(
            franchise_profile__franchise=self,
            user_type='DRIVER',
            franchise_profile__approval_status='PENDING'
        ).count()
    
    def get_pending_vehicles_count(self):
        # Veículos não têm approval_status ainda
        return 0


class FranchiseUser(models.Model):
    """
    Usuários associados a uma franquia com sistema de aprovação
    """
    ROLE_CHOICES = [
        ('OWNER', 'Dono da Franquia'),
        ('ADMIN', 'Administrador'),
        ('MANAGER', 'Gerente'),
        ('VIEWER', 'Visualizador'),
    ]
    
    APPROVAL_CHOICES = [
        ('PENDING', 'Pendente de Aprovação'),
        ('APPROVED', 'Aprovado'),
        ('REJECTED', 'Rejeitado'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='franchise_profile'
    )
    franchise = models.ForeignKey(
        Franchise,
        on_delete=models.CASCADE,
        related_name='users'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='VIEWER')
    is_active = models.BooleanField(default=True)
    
    # ===== Sistema de aprovação =====
    approval_status = models.CharField(
        max_length=20, 
        choices=APPROVAL_CHOICES, 
        default='APPROVED',
        help_text="Status de aprovação do cadastro"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_users'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'mety_franchise_users'

    def __str__(self):
        return f"{self.user.full_name} - {self.franchise.name} ({self.role})"
    
    def approve(self, approved_by_user):
        self.approval_status = 'APPROVED'
        self.approved_by = approved_by_user
        self.approved_at = timezone.now()
        self.is_active = True
        self.save()
        self.user.is_active = True
        self.user.save()
    
    def reject(self, rejected_by_user, reason=''):
        self.approval_status = 'REJECTED'
        self.approved_by = rejected_by_user
        self.approved_at = timezone.now()
        self.rejection_reason = reason
        self.is_active = False
        self.save()
        self.user.is_active = False
        self.user.save()
    
    def can_manage_drivers(self):
        return self.role in ['OWNER', 'ADMIN', 'MANAGER']
    
    def can_approve(self):
        return self.role in ['OWNER', 'ADMIN']
    
    def can_view_financial(self):
        return self.role in ['OWNER', 'ADMIN']
    
    def can_create_without_approval(self):
        return self.role in ['OWNER', 'ADMIN']
    
    def is_pending(self):
        return self.approval_status == 'PENDING'