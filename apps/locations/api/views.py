from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

from apps.locations.models import Municipality, Landmark
from .serializers import MunicipalitySerializer, LandmarkSerializer

class MunicipalityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para visualizar municípios (apenas leitura)
    """
    queryset = Municipality.objects.filter(is_active=True).order_by('name')
    serializer_class = MunicipalitySerializer
    permission_classes = [AllowAny]  # Qualquer um pode ver municípios
    
    @action(detail=True, methods=['get'])
    def landmarks(self, request, pk=None):
        """
        Lista pontos de referência de um município
        """
        municipality = self.get_object()
        landmarks = municipality.landmarks.filter(is_active=True)
        serializer = LandmarkSerializer(landmarks, many=True)
        return Response(serializer.data)

class LandmarkViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para visualizar pontos de referência (apenas leitura)
    """
    queryset = Landmark.objects.filter(is_active=True).order_by('name')
    serializer_class = LandmarkSerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """
        Lista pontos por categoria
        """
        category = request.query_params.get('category', None)
        if category:
            landmarks = self.queryset.filter(category=category)
            serializer = self.get_serializer(landmarks, many=True)
            return Response(serializer.data)
        return Response({'error': 'Categoria não fornecida'})
