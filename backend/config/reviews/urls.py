# reviews/urls.py
from django.urls import path
from .views import ReviewListCreateView, ReviewDetailView, PropertyReviewsView

urlpatterns = [
    path('', ReviewListCreateView.as_view(), name='review-list'),
    path('<int:pk>/', ReviewDetailView.as_view(), name='review-detail'),
    path('property/<int:property_id>/', PropertyReviewsView.as_view(), name='property-reviews'),
]