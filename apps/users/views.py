from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .api.serializers import UserSerializer

@require_POST
@csrf_protect
@login_required
def custom_logout(request):
    """
    View personalizada para logout que funciona com POST
    """
    logout(request)
    messages.success(request, 'Logout realizado com sucesso!')
    return redirect('admin:login')


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """
    View para atualizar o perfil do usuário autenticado
    Aceita PUT (atualização completa) ou PATCH (atualização parcial)
    """
    try:
        user = request.user
        data = request.data
        
        print(f"📝 Atualizando perfil do usuário: {user.phone}")
        print(f"📦 Dados recebidos: {data}")
        
        # Validações básicas
        if 'email' in data and User.objects.exclude(pk=user.pk).filter(email=data['email']).exists():
            return Response(
                {'error': 'Este email já está em uso por outro usuário'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if 'phone' in data and User.objects.exclude(pk=user.pk).filter(phone=data['phone']).exists():
            return Response(
                {'error': 'Este telefone já está em uso por outro usuário'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Atualizar campos permitidos
        allowed_fields = ['first_name', 'last_name', 'email', 'phone']
        
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])
        
        # Salvar alterações
        user.save()
        
        # Retornar dados atualizados
        serializer = UserSerializer(user)
        print(f"✅ Perfil atualizado com sucesso: {user.full_name}")
        
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except Exception as e:
        print(f"❌ Erro ao atualizar perfil: {str(e)}")
        return Response(
            {'error': f'Erro ao atualizar perfil: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """
    View para obter os dados do perfil do usuário autenticado
    """
    try:
        user = request.user
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(f"❌ Erro ao buscar perfil: {str(e)}")
        return Response(
            {'error': f'Erro ao buscar perfil: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """
    View para alterar a senha do usuário
    """
    try:
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        
        # Validações
        if not old_password or not new_password or not confirm_password:
            return Response(
                {'error': 'Todos os campos são obrigatórios'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not user.check_password(old_password):
            return Response(
                {'error': 'Senha atual incorreta'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if new_password != confirm_password:
            return Response(
                {'error': 'As novas senhas não coincidem'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if len(new_password) < 6:
            return Response(
                {'error': 'A nova senha deve ter pelo menos 6 caracteres'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Alterar senha
        user.set_password(new_password)
        user.save()
        
        return Response(
            {'message': 'Senha alterada com sucesso!'},
            status=status.HTTP_200_OK
        )
        
    except Exception as e:
        print(f"❌ Erro ao alterar senha: {str(e)}")
        return Response(
            {'error': f'Erro ao alterar senha: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
