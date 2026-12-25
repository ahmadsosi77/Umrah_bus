from django.db.models import QuerySet
from rest_framework.generics import ListAPIView, RetrieveAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated

from ..models import AgentMembership, Company
from ..permissions import IsCompanyAdmin
from ..serializers import AgentMembershipSerializer, CompanyDiscoverySerializer, CompanySerializer
from users.permissions import IsAgent


class CompanyListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CompanyDiscoverySerializer
    queryset = Company.objects.none()

    def get_queryset(self) -> QuerySet:
        user = self.request.user
        if getattr(self, "swagger_fake_view", False) or not user.is_authenticated:
            return Company.objects.none()
        if user.role == "agent":
            return Company.objects.filter(is_active=True)
        if user.role in {"admin", "user"}:
            staff = getattr(user, "company_staff", None)
            if staff and staff.is_active and staff.company.is_active:
                return Company.objects.filter(pk=staff.company_id, is_active=True)
        return Company.objects.none()


class CompanyDetailView(RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CompanyDiscoverySerializer
    queryset = Company.objects.all()

    def get_queryset(self):
        user = self.request.user
        companies = Company.objects.filter(is_active=True)
        if user.role == "agent":
            return companies
        if user.role in {"admin", "user"}:
            staff = getattr(user, "company_staff", None)
            if staff and staff.is_active:
                return companies.filter(pk=staff.company_id)
        return companies.none()


class MyCompanyView(RetrieveUpdateAPIView):
    permission_classes = [IsCompanyAdmin]
    serializer_class = CompanySerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return self.request.user.company_staff.company


class MyMembershipsView(ListAPIView):
    permission_classes = [IsAgent]
    serializer_class = AgentMembershipSerializer
    queryset = AgentMembership.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return AgentMembership.objects.none()
        return AgentMembership.objects.filter(agent=self.request.user).select_related("company")
