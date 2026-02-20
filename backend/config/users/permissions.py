# users/permissions.py
from rest_framework import permissions

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object or admins to edit/delete it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any authenticated request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Check if user is admin
        if request.user.role == 'ADMIN':
            return True
        
        # Check if user is owner of the property
        if hasattr(obj, 'owner'):
            return obj.owner == request.user
        
        # Check if user is tenant who made the booking
        if hasattr(obj, 'tenant'):
            return obj.tenant == request.user
        
        # Check if user owns the review (through booking)
        if hasattr(obj, 'booking'):
            return obj.booking.tenant == request.user
        
        return False

class IsTenantOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow tenants or admins to access.
    """
    
    def has_permission(self, request, view):
        return request.user.role in ['TENANT', 'ADMIN']

class IsOwnerOrAdminForBooking(permissions.BasePermission):
    """
    Custom permission for bookings: owners of the property or admins can manage.
    """
    
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        # Property owner can manage bookings for their properties
        if hasattr(obj, 'property'):
            return obj.property.owner == request.user
        
        # Tenant can view/manage their own bookings
        if hasattr(obj, 'tenant'):
            return obj.tenant == request.user
        
        return False