# properties/admin.py
from django.contrib import admin
from .models import Property, PropertyImage

class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'location', 'price_per_night', 'is_available', 'created_at')
    list_filter = ('is_available', 'location', 'bedrooms', 'bathrooms')
    search_fields = ('title', 'description', 'location', 'owner__email')
    inlines = [PropertyImageInline]

@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ('property', 'is_primary', 'uploaded_at')