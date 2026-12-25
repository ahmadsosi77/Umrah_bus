from django.urls import path

from .views.customers import ArchiveCustomerView, CustomerDetailView, CustomerListCreateView, ReactivateCustomerView

urlpatterns = [
    path("<uuid:pk>/archive/", ArchiveCustomerView.as_view(), name="customer-archive"),
    path("<uuid:pk>/reactivate/", ReactivateCustomerView.as_view(), name="customer-reactivate"),
    path("<uuid:pk>/", CustomerDetailView.as_view(), name="customer-detail"),
    path("", CustomerListCreateView.as_view(), name="customer-list"),
]
