# bookings/views.py
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.utils import timezone
from .models import Booking
from .serializers import BookingSerializer, BookingUpdateSerializer
from config.users.permissions import IsTenantOrAdmin, IsOwnerOrAdmin

class BookingListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BookingSerializer
        return BookingSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'ADMIN':
            return Booking.objects.all()
        elif user.role == 'OWNER':
            # Owners see bookings for their properties
            return Booking.objects.filter(property__owner=user)
        else:
            # Tenants see their own bookings
            return Booking.objects.filter(tenant=user)
    
    def perform_create(self, serializer):
        serializer.save()

class BookingDetailView(generics.RetrieveUpdateAPIView):
    queryset = Booking.objects.all()
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return BookingUpdateSerializer
        return BookingSerializer
    
    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsOwnerOrAdmin()]
    
    def perform_update(self, serializer):
        if self.request.user.role == 'OWNER' and serializer.validated_data.get('status') == 'CONFIRMED':
            serializer.save()
        elif self.request.user.role == 'TENANT' and serializer.validated_data.get('status') == 'CANCELLED':
            # Check if cancellation is allowed (e.g., more than 24 hours before check-in)
            booking = self.get_object()
            if booking.start_date > timezone.now().date():
                serializer.save()
            else:
                return Response(
                    {'error': 'Cannot cancel booking less than 24 hours before check-in'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            serializer.save()

class UserBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Booking.objects.filter(tenant=self.request.user)