import json
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q

from apps.trips.models import Trip
from apps.fleet.models import Vehicle
from .serializers import TripSerializer, CreateTripSerializer

class TripViewSet(viewsets.ModelViewSet):
    queryset = Trip.objects.all().order_by('-created_at')
    serializer_class = TripSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'ADMIN':
            return self.queryset
        elif user.user_type == 'DRIVER':
            return self.queryset.filter(Q(status='REQUESTED') | Q(driver=user)).distinct()
        else:
            return self.queryset.filter(passenger=user)

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateTripSerializer
        return TripSerializer

    def create(self, request, *args, **kwargs):
        if request.user.user_type != 'PASSENGER':
            return Response({'error': 'Apenas passageiros podem solicitar viagens'}, status=status.HTTP_403_FORBIDDEN)
        serializer = CreateTripSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response({'error': 'Dados invalidos', 'details': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        trip = serializer.save()
        output_serializer = TripSerializer(trip)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def pending(self, request):
        if request.user.user_type != 'DRIVER':
            return Response({'error': 'Apenas motoristas podem ver viagens pendentes'}, status=status.HTTP_403_FORBIDDEN)
        try:
            vehicle = Vehicle.objects.get(driver=request.user, status='AVAILABLE')
        except Vehicle.DoesNotExist:
            return Response([])
        trips = Trip.objects.filter(status='REQUESTED').order_by('-requested_at')
        serializer = self.get_serializer(trips, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def history(self, request):
        if request.user.user_type == 'DRIVER':
            trips = Trip.objects.filter(driver=request.user, status='COMPLETED')[:20]
        else:
            trips = Trip.objects.filter(passenger=request.user, status='COMPLETED')[:20]
        serializer = self.get_serializer(trips, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def my_trips(self, request):
        if request.user.user_type == 'DRIVER':
            trips = Trip.objects.filter(driver=request.user).order_by('-requested_at')[:50]
        else:
            trips = Trip.objects.filter(passenger=request.user).order_by('-requested_at')[:50]
        serializer = self.get_serializer(trips, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        trip = self.get_object()
        if trip.status != 'REQUESTED':
            return Response({'error': 'Viagem nao esta mais disponivel'}, status=status.HTTP_400_BAD_REQUEST)
        if request.user.user_type != 'DRIVER':
            return Response({'error': 'Apenas motoristas podem aceitar viagens'}, status=status.HTTP_403_FORBIDDEN)
        try:
            vehicle = Vehicle.objects.get(driver=request.user, status='AVAILABLE')
        except Vehicle.DoesNotExist:
            return Response({'error': 'Voce nao tem um veiculo disponivel'}, status=status.HTTP_400_BAD_REQUEST)
        trip.driver = request.user
        trip.vehicle = vehicle
        trip.status = 'ACCEPTED'
        trip.accepted_at = timezone.now()
        trip.save()
        vehicle.status = 'BUSY'
        vehicle.save()
        serializer = self.get_serializer(trip)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        trip = self.get_object()
        if trip.status != 'ACCEPTED':
            return Response({'error': 'Viagem nao pode ser iniciada'}, status=status.HTTP_400_BAD_REQUEST)
        if trip.driver != request.user:
            return Response({'error': 'Voce nao e o motorista desta viagem'}, status=status.HTTP_403_FORBIDDEN)
        trip.status = 'STARTED'
        trip.started_at = timezone.now()
        trip.save()
        serializer = self.get_serializer(trip)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        trip = self.get_object()
        if trip.status != 'STARTED':
            return Response({'error': 'Viagem nao pode ser completada'}, status=status.HTTP_400_BAD_REQUEST)
        if trip.driver != request.user:
            return Response({'error': 'Voce nao e o motorista desta viagem'}, status=status.HTTP_403_FORBIDDEN)
        trip.status = 'COMPLETED'
        trip.completed_at = timezone.now()
        trip.save()
        if trip.vehicle:
            trip.vehicle.status = 'AVAILABLE'
            trip.vehicle.save()
        serializer = self.get_serializer(trip)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        trip = self.get_object()
        if trip.status in ['COMPLETED', 'CANCELLED']:
            return Response({'error': 'Viagem nao pode ser cancelada'}, status=status.HTTP_400_BAD_REQUEST)
        if request.user != trip.passenger and request.user != trip.driver:
            return Response({'error': 'Sem permissao para cancelar'}, status=status.HTTP_403_FORBIDDEN)
        trip.status = 'CANCELLED'
        trip.save()
        if trip.vehicle and trip.vehicle.status == 'BUSY':
            trip.vehicle.status = 'AVAILABLE'
            trip.vehicle.save()
        serializer = self.get_serializer(trip)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        trip = self.get_object()
        if trip.status != 'COMPLETED':
            return Response({'error': 'Apenas viagens completadas podem ser avaliadas'}, status=status.HTTP_400_BAD_REQUEST)
        rating = request.data.get('rating')
        comment = request.data.get('comment', '')
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                raise ValueError
        except:
            return Response({'error': 'Avaliacao deve ser um numero entre 1 e 5'}, status=status.HTTP_400_BAD_REQUEST)
        trip.passenger_rating = rating
        trip.passenger_comment = comment
        trip.save()
        if trip.driver:
            from django.db import models
            driver_trips = Trip.objects.filter(driver=trip.driver, passenger_rating__isnull=False)
            avg_rating = driver_trips.aggregate(models.Avg('passenger_rating'))['passenger_rating__avg']
            trip.driver.rating = avg_rating
            trip.driver.save()
        return Response({'message': 'Avaliacao registrada com sucesso'})
