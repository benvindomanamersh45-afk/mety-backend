from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate
from apps.users.models import User
from .serializers import UserSerializer, UserRegisterSerializer, UserLoginSerializer, DriverSerializer
import random
import sys
import os

# Adicionar path do projeto para importar gmail_service
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from gmail_service import enviar_codigo_confirmacao

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create': 
            return UserRegisterSerializer
        return UserSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'login', 'register', 'verify_code', 'resend_code']: 
            return [AllowAny()]
        return super().get_permissions()
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Gerar código de verificação (6 dígitos)
            codigo = random.randint(100000, 999999)
            
            # Salvar código no usuário
            user.verification_code = str(codigo)
            user.save(update_fields=['verification_code'])
            
            # Enviar código por email
            email_enviado = enviar_codigo_confirmacao(user.email, codigo)
            
            return Response({
                'user': UserSerializer(user).data,
                'message': 'Usuário criado com sucesso! Verifique seu email para obter o código de confirmação.',
                'email_enviado': email_enviado
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def verify_code(self, request):
        email = request.data.get('email', '')
        codigo = request.data.get('code', '')
        
        if not email or not codigo:
            return Response({'error': 'Email e código são obrigatórios.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response({'error': 'Email não encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        
        if user.verification_code == codigo:
            user.is_verified = True
            user.verification_code = None
            user.save()
            
            from rest_framework_simplejwt.tokens import RefreshToken
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'message': 'Conta verificada com sucesso!',
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            })
        
        return Response({'error': 'Código inválido.'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def resend_code(self, request):
        email = request.data.get('email', '')
        
        if not email:
            return Response({'error': 'Email é obrigatório.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response({'error': 'Email não encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        
        # Gerar novo código
        codigo = random.randint(100000, 999999)
        user.verification_code = str(codigo)
        user.save(update_fields=['verification_code'])
        
        # Reenviar email
        email_enviado = enviar_codigo_confirmacao(user.email, codigo)
        
        return Response({'message': 'Código reenviado com sucesso!', 'email_enviado': email_enviado})
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        identifier = request.data.get('identifier') or request.data.get('phone', '')
        password = request.data.get('password', '')
        
        if not identifier or not password:
            return Response({'error': 'Email/Telefone e senha são obrigatórios.'}, status=status.HTTP_400_BAD_REQUEST)
        
        user = None
        if '@' in identifier:
            try:
                user_obj = User.objects.get(email__iexact=identifier)
                user = authenticate(phone=user_obj.phone, password=password)
            except User.DoesNotExist:
                return Response({'error': 'Email não encontrado.'}, status=status.HTTP_401_UNAUTHORIZED)
        else:
            if not identifier.startswith('+244'):
                identifier = '+244' + identifier.replace(' ', '').replace('-', '')
            user = authenticate(phone=identifier, password=password)
        
        if user:
            if not user.is_active:
                return Response({'error': 'Conta desativada.'}, status=status.HTTP_403_FORBIDDEN)
            
            # 🆕 VERIFICAR SE A CONTA ESTÁ VERIFICADA
            if not user.is_verified:
                return Response({
                    'error': 'Conta não verificada. Verifique seu email para obter o código de confirmação.',
                    'is_verified': False,
                    'email': user.email
                }, status=status.HTTP_403_FORBIDDEN)
            
            from rest_framework_simplejwt.tokens import RefreshToken
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data,
                'message': f'Bem-vindo(a), {user.first_name}!'
            })
        
        return Response({'error': 'Senha incorreta.'}, status=status.HTTP_401_UNAUTHORIZED)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        return Response(UserSerializer(request.user).data)
    
    @action(detail=False, methods=['get'])
    def drivers(self, request):
        drivers = User.objects.filter(user_type='DRIVER', is_active=True)
        return Response(DriverSerializer(drivers, many=True).data)
    
    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        user = self.get_object()
        user.is_verified = True
        user.save()
        return Response({'message': 'Usuário verificado com sucesso'})
