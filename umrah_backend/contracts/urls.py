from django.urls import path

from .views.contracts import (
    ActivateContractView,
    AvailableContractListView,
    ContractDetailView,
    ContractListCreateView,
    DeactivateContractView,
)

urlpatterns = [
    path("available/", AvailableContractListView.as_view(), name="contract-available"),
    path("<uuid:pk>/activate/", ActivateContractView.as_view(), name="contract-activate"),
    path("<uuid:pk>/deactivate/", DeactivateContractView.as_view(), name="contract-deactivate"),
    path("<uuid:pk>/", ContractDetailView.as_view(), name="contract-detail"),
    path("", ContractListCreateView.as_view(), name="contract-list"),
]
