# properties/urls.py
from django.urls import path
from .views import PropertyListCreateView, PropertyDetailView, OwnerPropertiesView

urlpatterns = [
    path('', PropertyListCreateView.as_view(), name='property-list'),
    path('<int:pk>/', PropertyDetailView.as_view(), name='property-detail'),
    path('owner/properties/', OwnerPropertiesView.as_view(), name='owner-properties'),
]