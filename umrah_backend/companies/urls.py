from django.urls import path

from .views.companies import CompanyDetailView, CompanyListView, MyCompanyView, MyMembershipsView

urlpatterns = [
    path("my-company/", MyCompanyView.as_view(), name="my-company"),
    path("my-memberships/", MyMembershipsView.as_view(), name="my-memberships"),
    path("", CompanyListView.as_view(), name="company-list"),
    path("<uuid:pk>/", CompanyDetailView.as_view(), name="company-detail"),
]
