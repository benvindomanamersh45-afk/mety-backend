"""
Middleware de segurança para o METY
- Registra tentativas de login falhas
- Registra acessos bloqueados por rate limit
- Monitora atividades suspeitas
"""

import logging
from datetime import datetime

logger = logging.getLogger('mety.security')


class SecurityLoggingMiddleware:
    """
    Middleware que registra todas as requisições para auditoria de segurança.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        self._log_request(request)
        response = self.get_response(request)
        if response.status_code >= 400:
            self._log_error(request, response)
        return response
    
    def _log_request(self, request):
        ip = self._get_client_ip(request)
        user = request.user if request.user.is_authenticated else 'Anonymous'
        method = request.method
        path = request.path
        if '/api/' in path:
            logger.info(
                f'Requisição: {method} {path} | IP: {ip} | User: {user}',
                extra={'ip': ip, 'user': str(user)}
            )
    
    def _log_error(self, request, response):
        ip = self._get_client_ip(request)
        user = request.user if request.user.is_authenticated else 'Anonymous'
        logger.warning(
            f'ERRO {response.status_code}: {request.method} {request.path} | IP: {ip}',
            extra={'ip': ip, 'user': str(user)}
        )
    
    def _get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', 'unknown')
        return ip


class RateLimitLoggingMiddleware:
    """
    Middleware que registra quando um IP é bloqueado por rate limiting.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code == 429:
            ip = self._get_client_ip(request)
            logger.warning(
                f'🚫 RATE LIMIT EXCEDIDO | IP: {ip} | Path: {request.path}',
                extra={'ip': ip, 'user': str(request.user)}
            )
        return response
    
    def _get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', 'unknown')
        return ip
