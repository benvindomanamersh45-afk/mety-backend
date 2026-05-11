import json
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q
import json

from apps.trips.models import Trip
from apps.fleet.models import Vehicle
from .serializers import TripSerializer, CreateTripSerializer

class TripViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar viagens
    """
    queryset = Trip.objects.all().order_by('-created_at')
    serializer_class = TripSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtra viagens por tipo de usuário"""
        user = self.request.user
        
        # Admin vê todas
        if user.user_type == 'ADMIN':
            return self.queryset
        
        # Motorista vê TODAS as viagens pendentes (REQUESTED)
        # E também as viagens que ele aceitou
        elif user.user_type == 'DRIVER':
            return self.queryset.filter(
                Q(status='REQUESTED') | Q(driver=user)
            ).distinct()
        
        # Passageiro vê apenas suas próprias viagens
        else:  # PASSENGER
            return self.queryset.filter(passenger=user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CreateTripSerializer
        return TripSerializer
    
    def create(self, request, *args, **kwargs):
        """
        Cria uma nova viagem com debug detalhado
        """
        print("="*50)
        print("🚀 NOVA SOLICITAÇÃO DE VIAGEM")
        print("="*50)
        print("📦 Dados recebidos:")
        print(json.dumps(request.data, indent=2, ensure_ascii=False))
        print("-"*50)
        print("👤 Usuário: {}".format(request.user.phone))
        print("👤 Tipo: {}".format(request.user.user_type))
        print("="*50)
        
        # Verificar se é passageiro
        if request.user.user_type != 'PASSENGER':
            return Response(
                {'error': 'Apenas passageiros podem solicitar viagens'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Usar o CreateTripSerializer com o contexto da requisição
        serializer = CreateTripSerializer(data=request.data, context={'request': request})
        
        # Validar e mostrar erros detalhados
        if not serializer.is_valid():
            print("❌ ERROS DE VALIDAÇÃO ENCONTRADOS:")
            print(json.dumps(serializer.errors, indent=2, ensure_ascii=False))
            return Response(
                {
                    'error': 'Dados inválidos',
                    'details': serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Salvar a viagem
        print("✅ Dados válidos, salvando...")
        trip = serializer.save()
        
        print("✅ Viagem criada com sucesso!")
        print(f"🆔 ID: {trip.id}")
        print(f"💰 Preço: {trip.price}")
        print(f"📊 Status: {trip.status}")
        print(f"📍 Origem: {trip.pickup_address}")
        print(f"🏁 Destino: {trip.destination_address}")
        print("="*50)
        
        # Retornar o TripSerializer completo
        output_serializer = TripSerializer(trip)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)
    
    def perform_create(self, serializer):
        pass
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """
        Lista TODAS as viagens pendentes (REQUESTED) para motoristas
        """
        if request.user.user_type != 'DRIVER':
            return Response(
                {'error': 'Apenas motoristas podem ver viagens pendentes'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Verificar se o motorista TEM um veículo disponível
        try:
            vehicle = Vehicle.objects.get(driver=request.user, status='AVAILABLE')
            print(f"🚗 Motorista {request.user.phone} tem veículo disponível: {vehicle.plate_number}")
        except Vehicle.DoesNotExist:
            print(f"⚠️ Motorista {request.user.phone} não tem veículo disponível")
            return Response([])
        
        trips = Trip.objects.filter(status='REQUESTED').order_by('-requested_at')
        
        print(f"🔍 Motorista {request.user.phone} buscou viagens pendentes")
        print(f"📊 Encontradas {trips.count()} viagens disponíveis")
        
        serializer = self.get_serializer(trips, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """
        Histórico de viagens do usuário (completadas)
        """
        if request.user.user_type == 'DRIVER':
            trips = Trip.objects.filter(
                driver=request.user, 
                status='COMPLETED'
            )[:20]
        else:
            trips = Trip.objects.filter(
                passenger=request.user, 
                status='COMPLETED'
            )[:20]
            
        serializer = self.get_serializer(trips, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """
        Motorista aceita viagem - CORRIGIDO com salvamento do veículo
        """
        trip = self.get_object()
        
        print("="*50)
        print("✅ ACEITANDO VIAGEM")
        print(f"🆔 ID: {trip.id}")
        print(f"👤 Motorista: {request.user.phone}")
        print(f"📊 Status atual da viagem: {trip.status}")
        
        if trip.status != 'REQUESTED':
            print(f"❌ ERRO: Viagem não está mais disponível (status: {trip.status})")
            return Response(
                {'error': 'Viagem não está mais disponível'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if request.user.user_type != 'DRIVER':
            return Response(
                {'error': 'Apenas motoristas podem aceitar viagens'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Verificar se motorista tem veículo disponível
        try:
            vehicle = Vehicle.objects.get(driver=request.user, status='AVAILABLE')
            print(f"🚗 Veículo encontrado: {vehicle.plate_number} (Status: {vehicle.status})")
        except Vehicle.DoesNotExist:
            print(f"❌ ERRO: Motorista {request.user.phone} não tem veículo disponível")
            return Response(
                {'error': 'Você não tem um veículo disponível'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Associar veículo e motorista à viagem
        trip.driver = request.user
        trip.vehicle = vehicle  # ← AGORA SALVA O VEÍCULO NA VIAGEM
        trip.status = 'ACCEPTED'
        trip.accepted_at = timezone.now()
        trip.save()
        print(f"✅ Viagem aceita. Status: {trip.status}")
        print(f"🚗 Veículo associado à viagem: {trip.vehicle.plate_number}")
        
        # Atualizar status do veículo
        vehicle.status = 'BUSY'
        vehicle.save()
        print(f"🚗 Veículo {vehicle.plate_number} agora está BUSY")
        
        print(f"✅ Motorista {request.user.phone} aceitou viagem #{trip.id}")
        print("="*50)
        
        serializer = self.get_serializer(trip)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """
        Iniciar viagem
        """
        trip = self.get_object()
        
        if trip.status != 'ACCEPTED':
            return Response(
                {'error': 'Viagem não pode ser iniciada'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if trip.driver != request.user:
            return Response(
                {'error': 'Você não é o motorista desta viagem'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        trip.status = 'STARTED'
        trip.started_at = timezone.now()
        trip.save()
        
        serializer = self.get_serializer(trip)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """
        Completar viagem - CORRIGIDO
        """
        trip = self.get_object()
        
        print("="*50)
        print("🏁 COMPLETANDO VIAGEM")
        print(f"🆔 ID: {trip.id}")
        print(f"📊 Status atual: {trip.status}")
        print(f"👤 Motorista: {request.user.phone}")
        
        if trip.status != 'STARTED':
            print(f"❌ ERRO: Viagem não está em andamento (status: {trip.status})")
            return Response(
                {'error': 'Viagem não pode ser completada'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if trip.driver != request.user:
            print(f"❌ ERRO: Motorista {request.user.phone} não é o dono da viagem")
            return Response(
                {'error': 'Você não é o motorista desta viagem'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Completar a viagem
        trip.status = 'COMPLETED'
        trip.completed_at = timezone.now()
        trip.save()
        print(f"✅ Viagem completada. Novo status: {trip.status}")
        
        # Liberar veículo
        if trip.vehicle:
            print(f"🚗 Liberando veículo: {trip.vehicle.plate_number}")
            print(f"   Status atual: {trip.vehicle.status}")
            trip.vehicle.status = 'AVAILABLE'
            trip.vehicle.save()
            print(f"   Novo status: {trip.vehicle.status}")
            print(f"✅ Veículo liberado com sucesso!")
        else:
            print("⚠️ ATENÇÃO: Nenhum veículo associado à viagem!")
        
        print("="*50)
        
        serializer = self.get_serializer(trip)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        Cancelar viagem (passageiro ou motorista)
        """
        trip = self.get_object()
        
        if trip.status in ['COMPLETED', 'CANCELLED']:
            return Response(
                {'error': 'Viagem não pode ser cancelada'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if request.user != trip.passenger and request.user != trip.driver:
            return Response(
                {'error': 'Sem permissão para cancelar'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        trip.status = 'CANCELLED'
        trip.save()
        
        if trip.vehicle and trip.vehicle.status == 'BUSY':
            trip.vehicle.status = 'AVAILABLE'
            trip.vehicle.save()
        
        serializer = self.get_serializer(trip)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        """
        Avaliar viagem
        """
        trip = self.get_object()
        
        if trip.status != 'COMPLETED':
            return Response(
                {'error': 'Apenas viagens completadas podem ser avaliadas'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        rating = request.data.get('rating')
        comment = request.data.get('comment', '')
        
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                raise ValueError
        except:
            return Response(
                {'error': 'Avaliação deve ser um número entre 1 e 5'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        trip.passenger_rating = rating
        trip.passenger_comment = comment
        trip.save()
        
        if trip.driver:
            driver_trips = Trip.objects.filter(
                driver=trip.driver, 
                passenger_rating__isnull=False
            )
            avg_rating = driver_trips.aggregate(models.Avg('passenger_rating'))['passenger_rating__avg']
            trip.driver.rating = avg_rating
            trip.driver.save()
        
        return Response({'message': 'Avaliação registrada com sucesso'})
