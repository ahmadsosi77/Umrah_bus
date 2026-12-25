from django.urls import path

from .views import RemoveTravelRequestCustomerView, SubmitTravelRequestView, TravelRequestCustomersView, TravelRequestDetailView, TravelRequestListCreateView

urlpatterns = [
    path("<uuid:pk>/customers/<uuid:customer_id>/", RemoveTravelRequestCustomerView.as_view(), name="travel-request-customer-detail"),
    path("<uuid:pk>/customers/", TravelRequestCustomersView.as_view(), name="travel-request-customers"),
    path("<uuid:pk>/submit/", SubmitTravelRequestView.as_view(), name="travel-request-submit"),
    path("<uuid:pk>/", TravelRequestDetailView.as_view(), name="travel-request-detail"),
    path("", TravelRequestListCreateView.as_view(), name="travel-request-list"),
]
