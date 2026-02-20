# bookings/serializers.py
from rest_framework import serializers
from .models import Booking
from properties.serializers import PropertySerializer

class BookingSerializer(serializers.ModelSerializer):
    property_details = PropertySerializer(source='property', read_only=True)
    tenant_email = serializers.ReadOnlyField(source='tenant.email')
    
    class Meta:
        model = Booking
        fields = ['id', 'tenant', 'tenant_email', 'property', 'property_details', 
                 'start_date', 'end_date', 'total_price', 'status', 
                 'guests_count', 'special_requests', 'created_at']
        read_only_fields = ['tenant', 'total_price', 'status', 'created_at']
    
    def validate(self, data):
        property = data.get('property')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        guests_count = data.get('guests_count', 1)
        
        # Check if tenant is booking own property
        if property.owner == self.context['request'].user:
            raise serializers.ValidationError("Owners cannot book their own properties")
        
        # Check guest count
        if guests_count > property.max_guests:
            raise serializers.ValidationError(f"Maximum guests allowed: {property.max_guests}")
        
        # Calculate total price
        nights = (end_date - start_date).days
        data['total_price'] = nights * property.price_per_night
        
        return data
    
    def create(self, validated_data):
        validated_data['tenant'] = self.context['request'].user
        validated_data['status'] = 'PENDING'
        return super().create(validated_data)

class BookingUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['status', 'special_requests']
    
    def validate_status(self, value):
        if value not in ['CONFIRMED', 'CANCELLED']:
            raise serializers.ValidationError("Invalid status update")
        return value