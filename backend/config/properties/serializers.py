# properties/serializers.py
from rest_framework import serializers
from .models import Property, PropertyImage

class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyImage
        fields = ['id', 'image', 'is_primary', 'uploaded_at']

class PropertySerializer(serializers.ModelSerializer):
    images = PropertyImageSerializer(many=True, read_only=True)
    owner_email = serializers.ReadOnlyField(source='owner.email')
    average_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = Property
        fields = ['id', 'owner', 'owner_email', 'title', 'description', 'price_per_night', 
                 'location', 'address', 'bedrooms', 'bathrooms', 'max_guests', 
                 'is_available', 'created_at', 'images', 'average_rating']
        read_only_fields = ['owner', 'created_at']
    
    def get_average_rating(self, obj):
        reviews = obj.bookings.filter(status='COMPLETED', review__isnull=False)
        if reviews.exists():
            total = sum(review.review.rating for review in reviews if hasattr(review, 'review'))
            count = reviews.count()
            return total / count if count > 0 else None
        return None
    
    def validate_price_per_night(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0")
        return value

class PropertyCreateUpdateSerializer(serializers.ModelSerializer):
    images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Property
        fields = ['title', 'description', 'price_per_night', 'location', 
                 'address', 'bedrooms', 'bathrooms', 'max_guests', 'images']
    
    def create(self, validated_data):
        images = validated_data.pop('images', [])
        property = Property.objects.create(**validated_data)
        
        for index, image in enumerate(images):
            PropertyImage.objects.create(
                property=property,
                image=image,
                is_primary=(index == 0)
            )
        
        return property
    
    def update(self, instance, validated_data):
        images = validated_data.pop('images', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if images:
            # Remove old images
            instance.images.all().delete()
            # Add new images
            for index, image in enumerate(images):
                PropertyImage.objects.create(
                    property=instance,
                    image=image,
                    is_primary=(index == 0)
                )
        
        return instance