from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# Personalizar títulos do admin
admin.site.site_header = "Katokampos Admin"
admin.site.site_title = "Katokampos"
admin.site.index_title = "Painel de Controle"

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API URLs - cada app em seu próprio namespace
    path('api/', include('apps.users.api.urls')),
    path('api/', include('apps.fleet.api.urls')),
    path('api/', include('apps.locations.api.urls')),
    path('api/', include('apps.trips.api.urls')),
    path('api/', include('apps.payments.api.urls')),
    path('api/franchises/', include('apps.franchises.urls')),
    
    # PAINEL DO FRANQUEADO (WEB) - URL para acesso dos franqueados
    path('franchise/', include('apps.franchises.urls')),
    
    # JWT Authentication
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
