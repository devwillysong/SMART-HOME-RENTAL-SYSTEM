# reviews/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from config.bookings.models import Booking

class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['booking'], name='unique_booking_review')
        ]
    
    def clean(self):
        if self.booking.status != 'COMPLETED':
            raise ValidationError('Reviews can only be submitted for completed bookings')
        
        if self.booking.tenant != self.booking.tenant:
            raise ValidationError('Only the tenant who made the booking can review it')
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Review for {self.booking.property.title} - Rating: {self.rating}"