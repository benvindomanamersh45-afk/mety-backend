from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.fleet.models import Vehicle
from .serializers import VehicleSerializer, VehicleListSerializer

class VehicleViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar veículos da frota
    """
    queryset = Vehicle.objects.all().order_by('plate_number')
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return VehicleListSerializer
        return VehicleSerializer
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """
        Lista veículos disponíveis - APENAS UM POR CATEGORIA
        """
        # Pegar todos os veículos disponíveis e ativos
        vehicles = self.queryset.filter(status='AVAILABLE', is_active=True)
        
        # Agrupar por categoria e pegar apenas o primeiro de cada categoria
        unique_vehicles = {}
        for v in vehicles:
            if v.category not in unique_vehicles:
                unique_vehicles[v.category] = v
        
        # Converter o dicionário para lista
        result = list(unique_vehicles.values())
        
        print(f"📊 Veículos disponíveis no total: {vehicles.count()}")
        print(f"📊 Veículos únicos por categoria: {len(result)}")
        
        serializer = VehicleListSerializer(result, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """
        Lista veículos por categoria
        """
        category = request.query_params.get('category', None)
        if category:
            vehicles = self.queryset.filter(category=category, is_active=True)
        else:
            vehicles = self.queryset.filter(is_active=True)
        
        serializer = VehicleListSerializer(vehicles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def update_location(self, request, pk=None):
        """
        Atualiza localização do veículo
        """
        vehicle = self.get_object()
        latitude = request.data.get('latitude')
        longitude = request.data.get('longitude')
        
        if latitude and longitude:
            vehicle.current_latitude = latitude
            vehicle.current_longitude = longitude
            vehicle.save()
            return Response({'message': 'Localização atualizada'})
        
        return Response({'error': 'Latitude e longitude são obrigatórias'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """
        Altera status do veículo
        """
        vehicle = self.get_object()
        status_novo = request.data.get('status')
        
        if status_novo in dict(Vehicle.STATUS_CHOICES).keys():
            vehicle.status = status_novo
            vehicle.save()
            return Response({'message': f'Status alterado para {status_novo}'})
        
        return Response({'error': 'Status inválido'}, 
                       status=status.HTTP_400_BAD_REQUEST)
