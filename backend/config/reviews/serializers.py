# reviews/serializers.py
from rest_framework import serializers
from .models import Review
from config.bookings.models import Booking

class ReviewSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source='booking.tenant.username', read_only=True)
    property_title = serializers.CharField(source='booking.property.title', read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'booking', 'rating', 'comment', 'created_at', 'tenant_name', 'property_title']
        read_only_fields = ['created_at']
    
    def validate(self, data):
        booking = data.get('booking')
        
        # Check if booking exists and is completed
        if not Booking.objects.filter(id=booking.id, status='COMPLETED').exists():
            raise serializers.ValidationError("Reviews can only be submitted for completed bookings")
        
        # Check if user is the tenant who made the booking
        if booking.tenant != self.context['request'].user:
            raise serializers.ValidationError("You can only review your own bookings")
        
        # Check if review already exists
        if Review.objects.filter(booking=booking).exists():
            raise serializers.ValidationError("A review for this booking already exists")
        
        return data