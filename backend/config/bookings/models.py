# bookings/models.py
from django.db import models
from django.core.exceptions import ValidationError
from config.users.models import User
from config.properties.models import Property

class Booking(models.Model):
    class BookingStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        COMPLETED = 'COMPLETED', 'Completed'
    
    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings', limit_choices_to={'role': 'TENANT'})
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='bookings')
    start_date = models.DateField()
    end_date = models.DateField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=BookingStatus.choices, default=BookingStatus.PENDING)
    guests_count = models.IntegerField(default=1)
    special_requests = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['property', 'start_date', 'end_date'],
                name='unique_booking_dates'
            )
        ]
    
    def clean(self):
        if self.start_date >= self.end_date:
            raise ValidationError('End date must be after start date')
        
        if self.start_date < date.today():
            raise ValidationError('Start date cannot be in the past')
        
        # Check for overlapping bookings
        overlapping = Booking.objects.filter(
            property=self.property,
            status__in=['PENDING', 'CONFIRMED']
        ).exclude(pk=self.pk).filter(
            models.Q(start_date__range=[self.start_date, self.end_date]) |
            models.Q(end_date__range=[self.start_date, self.end_date]) |
            models.Q(start_date__lte=self.start_date, end_date__gte=self.end_date)
        )
        
        if overlapping.exists():
            raise ValidationError('Property is already booked for these dates')
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Booking by {self.tenant.email} for {self.property.title}"