# bookings/urls.py
from django.urls import path
from .views import BookingListCreateView, BookingDetailView, UserBookingsView

urlpatterns = [
    path('', BookingListCreateView.as_view(), name='booking-list'),
    path('<int:pk>/', BookingDetailView.as_view(), name='booking-detail'),
    path('my-bookings/', UserBookingsView.as_view(), name='my-bookings'),
]