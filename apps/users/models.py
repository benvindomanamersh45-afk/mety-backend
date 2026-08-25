from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils import timezone

# ===== MANAGER PERSONALIZADO =====
class UserManager(BaseUserManager):
    """Manager personalizado para User sem username"""
    
    def create_user(self, phone, email=None, password=None, **extra_fields):
        """
        Cria e salva um usuário com o telefone e password.
        """
        if not phone:
            raise ValueError('O telefone é obrigatório')
        
        if email:
            email = self.normalize_email(email)
        
        # Garantir valores padrão
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        
        user = self.model(
            phone=phone,
            email=email,
            **extra_fields
        )
        
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone, email=None, password=None, **extra_fields):
        """
        Cria e salva um superusuário.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('user_type', 'ADMIN')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superusuário precisa ter is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superusuário precisa ter is_superuser=True')
        
        return self.create_user(phone, email, password, **extra_fields)


# ===== MODELO USER =====
class User(AbstractUser):
    """
    Modelo personalizado de usuário para o Katokampos
    Suporta: Passageiros, Motoristas e Administradores
    """
    
    # Remover username (vamos usar phone como identificador principal)
    username = None
    
    # Tipos de usuário
    USER_TYPE_CHOICES = (
        ('PASSENGER', 'Passageiro'),
        ('DRIVER', 'Motorista'),
        ('ADMIN', 'Administrador'),
    )
    
    # Províncias de Angola (foco Lunda Sul)
    PROVINCE_CHOICES = (
        ('LUNDA_SUL', 'Lunda Sul'),
        ('LUNDA_NORTE', 'Lunda Norte'),
        ('LUANDA', 'Luanda'),
        ('BIE', 'Bié'),
        ('MALANJE', 'Malanje'),
        ('OUTRA', 'Outra'),
    )
    
    # ========== CAMPOS OBRIGATÓRIOS ==========
    phone = models.CharField(
        max_length=15, 
        unique=True,
        help_text="Número de telefone (ex: +244923000001)"
    )
    
    email = models.EmailField(
        unique=True,
        help_text="E-mail válido"
    )
    
    first_name = models.CharField(
        max_length=50,
        help_text="Primeiro nome"
    )
    
    last_name = models.CharField(
        max_length=50,
        help_text="Último nome"
    )
    
    # ========== CAMPOS OPCIONAIS (CORRIGIDOS) ==========
    bi_number = models.CharField(
        max_length=50,
        unique=True,
        null=True,        # ← permite NULL no banco
        blank=True,       # ← permite vazio no formulário
        help_text="Bilhete de Identidade (opcional)"
    )
    
    nif = models.CharField(
        max_length=50,
        unique=True, 
        null=True,        # ← permite NULL no banco
        blank=True,       # ← permite vazio no formulário
        help_text="Número de Identificação Fiscal (opcional)"
    )
    
    # ========== CAMPOS DE LOCALIZAÇÃO ==========
    province = models.CharField(
        max_length=20,
        choices=PROVINCE_CHOICES,
        default='LUNDA_SUL',
        help_text="Província"
    )
    
    municipality = models.CharField(
        max_length=100,
        help_text="Município (ex: Saurimo, Cassengo, Muangueji)"
    )
    
    neighborhood = models.CharField(
        max_length=100,
        blank=True,
        help_text="Bairro (opcional)"
    )
    
    # ========== CAMPOS DE TIPO ==========
    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='PASSENGER',
        help_text="Tipo de usuário no sistema"
    )
    
    # ========== CAMPOS DE STATUS ==========
    is_active = models.BooleanField(
        default=True,
        help_text="Usuário ativo?"
    )
    
    is_verified = models.BooleanField(
        default=False,
        help_text="Conta verificada?"
    )
    
    # ========== CÓDIGO DE VERIFICAÇÃO ==========
    verification_code = models.CharField(
        max_length=6,
        null=True,
        blank=True,
        help_text="Código de verificação por email"
    )
    
    # ========== CAMPOS DE DOCUMENTAÇÃO ==========
    birth_date = models.DateField(
        null=True,
        blank=True,
        help_text="Data de nascimento"
    )
    
    # ========== CAMPOS ESTATÍSTICOS ==========
    total_trips = models.IntegerField(
        default=0,
        help_text="Total de viagens realizadas"
    )
    
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.0,
        help_text="Avaliação média (0-5)"
    )
    
    # ========== TIMESTAMPS ==========
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Data de criação"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Data da última atualização"
    )
    
    # ========== MANAGER PERSONALIZADO ==========
    objects = UserManager()
    
    # ========== CONFIGURAÇÕES ==========
    USERNAME_FIELD = 'phone'  # Login com telefone
    REQUIRED_FIELDS = ['email', 'first_name', 'last_name']  # Campos obrigatórios além de phone
    
    class Meta:
        db_table = 'katokampos_users'
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['phone']),
            models.Index(fields=['email']),
            models.Index(fields=['user_type']),
            models.Index(fields=['municipality']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.phone})"
    
    # ========== MÉTODOS ÚTEIS ==========
    
    @property
    def full_name(self):
        """Retorna o nome completo do usuário"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def is_driver(self):
        """Verifica se é motorista"""
        return self.user_type == 'DRIVER'
    
    def is_passenger(self):
        """Verifica se é passageiro"""
        return self.user_type == 'PASSENGER'
    
    def is_admin_user(self):
        """Verifica se é administrador"""
        return self.user_type == 'ADMIN' or self.is_superuser
    
    def get_rating_display(self):
        """Retorna rating formatado"""
        return f"{self.rating:.1f} ⭐"
    
    def increment_trips(self):
        """Incrementa contador de viagens"""
        self.total_trips += 1
        self.save(update_fields=['total_trips'])
    
    def save(self, *args, **kwargs):
        """
        Sobrescreve save para garantir:
        - is_staff para admins
        - superuser para admins
        """
        if self.user_type == 'ADMIN':
            self.is_staff = True
        else:
            self.is_staff = False
            
        super().save(*args, **kwargs)