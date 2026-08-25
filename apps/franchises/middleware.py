from django.http import JsonResponse
from rest_framework import status

class FranchiseBlockMiddleware:
    """
    Middleware para bloquear acesso de motoristas de franquias bloqueadas
    """
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # URLs que não devem ser bloqueadas
        excluded_urls = [
            '/admin/',
            '/api/auth/login/',
            '/api/auth/register/',
            '/api/trips/pending/',
            '/api/users/login/',
            '/api/users/register/',
        ]
        
        # Verificar se é uma URL excluída
        for url in excluded_urls:
            if request.path.startswith(url):
                return self.get_response(request)
        
        # Verificar se o usuário está autenticado
        if hasattr(request, 'user') and request.user and request.user.is_authenticated:
            # Se for motorista
            if request.user.user_type == 'DRIVER':
                # Verificar se o motorista tem uma franquia
                if hasattr(request.user, 'franchise_profile'):
                    franchise = request.user.franchise_profile.franchise
                    
                    # Verificar se a franquia está bloqueada
                    if franchise.is_blocked():
                        return JsonResponse({
                            'error': 'Sua franquia está bloqueada. Contate o administrador.',
                            'code': 'FRANCHISE_BLOCKED',
                            'franchise': franchise.name
                        }, status=status.HTTP_403_FORBIDDEN)
        
        return self.get_response(request)
