from django.http import JsonResponse
from django.urls import resolve
from .models import License

class LicenseMiddleware:
    """
    Middleware que bloqueia o sistema se a licença do desenvolvedor não estiver ativa
    O desenvolvedor tem poder TOTAL sobre o sistema
    """
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # URLs que NUNCA devem ser bloqueadas (para o desenvolvedor poder acessar)
        excluded_urls = [
            'admin/login/',
            'api/licenses/validate/',
            'api/licenses/master_status/',
            'api/auth/login/',
            'api/licenses/developer/',
        ]
        
        current_path = request.path
        
        for url in excluded_urls:
            if url in current_path:
                return self.get_response(request)
        
        # Verificar licença do DESENVOLVEDOR
        try:
            dev_license = License.objects.filter(
                license_type='DEVELOPER', 
                is_active=True
            ).first()
            
            if not dev_license or not dev_license.is_valid():
                return JsonResponse({
                    'error': 'SISTEMA BLOQUEADO. Contate o desenvolvedor.',
                    'code': 'DEV_LICENSE_EXPIRED'
                }, status=403)
                
        except Exception:
            return JsonResponse({
                'error': 'Erro ao validar licença do desenvolvedor.',
                'code': 'DEV_LICENSE_ERROR'
            }, status=500)
        
        return self.get_response(request)
