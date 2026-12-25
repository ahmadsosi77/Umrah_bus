from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from uuid import UUID
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListCreateAPIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from companies.models import AgentMembership
from ..permissions import CustomerAccessPermission
from ..models import Customer
from ..serializers import CustomerSerializer, CustomerWriteSerializer, EmptyActionSerializer


def _staff_company(user):
    staff = getattr(user, "company_staff", None)
    if not staff or not staff.is_active or not staff.company.is_active:
        return None
    return staff.company


def _company_for_agent(user, company_id):
    if not company_id:
        raise ValidationError({"company_id": "حدد الشركة المطلوبة."})
    try:
        company_id = UUID(str(company_id))
    except (TypeError, ValueError) as error:
        raise ValidationError({"company_id": "معرّف الشركة غير صالح."}) from error
    membership = AgentMembership.objects.filter(
        agent=user,
        company_id=company_id,
        status=AgentMembership.Status.APPROVED,
        company__is_active=True,
    ).select_related("company").first()
    if not membership:
        raise NotFound()
    return membership.company


class CustomerListCreateView(ListCreateAPIView):
    permission_classes = [CustomerAccessPermission]
    serializer_class = CustomerSerializer
    queryset = Customer.objects.none()
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return Customer.objects.none()
        user = self.request.user
        if user.role == "agent":
            company = _company_for_agent(user, self.request.query_params.get("company_id"))
            queryset = Customer.objects.filter(company=company, agent=user)
        else:
            company = _staff_company(user)
            if not company:
                return Customer.objects.none()
            queryset = Customer.objects.filter(company=company)
        active = self.request.query_params.get("is_active")
        if active in {"true", "false"}:
            queryset = queryset.filter(is_active=(active == "true"))
        gender = self.request.query_params.get("gender")
        if gender in Customer.Gender.values:
            queryset = queryset.filter(gender=gender)
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(Q(full_name__icontains=search) | Q(nationality__icontains=search))
        return queryset.select_related("company", "created_by", "agent").order_by("full_name", "created_at")

    @extend_schema(request=CustomerWriteSerializer, responses={201: CustomerSerializer})
    def post(self, request, *args, **kwargs):
        serializer = CustomerWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        requested_company = data.pop("company_id", None)
        if request.user.role == "agent":
            company = _company_for_agent(request.user, requested_company)
            owner = request.user
        else:
            company = _staff_company(request.user)
            if not company:
                raise NotFound()
            if requested_company and str(requested_company) != str(company.pk):
                raise NotFound()
            owner = None
        try:
            customer = Customer.objects.create(company=company, created_by=request.user, agent=owner, **data)
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict) from error
        return Response(CustomerSerializer(customer).data, status=status.HTTP_201_CREATED)


class CustomerDetailView(GenericAPIView):
    permission_classes = [CustomerAccessPermission]
    serializer_class = CustomerSerializer
    queryset = Customer.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return Customer.objects.none()
        user = self.request.user
        if user.role == "agent":
            memberships = AgentMembership.objects.filter(
                agent=user, status=AgentMembership.Status.APPROVED, company__is_active=True,
            ).values("company_id")
            queryset = Customer.objects.filter(company_id__in=memberships, agent=user)
        else:
            company = _staff_company(user)
            queryset = Customer.objects.filter(company=company) if company else Customer.objects.none()
        return queryset.select_related("company", "created_by", "agent")

    def get_object(self, pk):
        customer = self.get_queryset().filter(pk=pk).first()
        if not customer:
            raise NotFound()
        return customer

    def get(self, request, pk):
        return Response(CustomerSerializer(self.get_object(pk)).data)

    @extend_schema(request=CustomerWriteSerializer, responses=CustomerSerializer)
    def patch(self, request, pk):
        customer = self.get_object(pk)
        if request.user.role == "agent" and customer.agent_id != request.user.pk:
            raise NotFound()
        if "company_id" in request.data:
            raise ValidationError({"company_id": "لا يمكن تغيير الشركة بعد إنشاء العميل."})
        serializer = CustomerWriteSerializer(customer, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.validated_data.pop("company_id", None)
        for field, value in serializer.validated_data.items():
            setattr(customer, field, value)
        try:
            if serializer.validated_data:
                customer.save()
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict) from error
        return Response(CustomerSerializer(customer).data)


class CustomerStatusView(GenericAPIView):
    permission_classes = [CustomerAccessPermission]
    serializer_class = EmptyActionSerializer
    queryset = Customer.objects.none()
    action = ""

    def post(self, request, pk):
        user = request.user
        if user.role == "agent":
            customer = Customer.objects.filter(pk=pk, agent=user, company__is_active=True).first()
            if customer and not user.agent_memberships.filter(company=customer.company, status="approved").exists():
                customer = None
        else:
            company = _staff_company(user)
            customer = Customer.objects.filter(pk=pk, company=company).first() if company else None
        if not customer:
            raise NotFound()
        active = self.action == "reactivate"
        if customer.is_active == active:
            raise ValidationError({"status": "لا يمكن تغيير حالة العميل الحالية."})
        customer.is_active = active
        customer.save(update_fields=["is_active", "updated_at"])
        return Response(CustomerSerializer(customer).data)


class ArchiveCustomerView(CustomerStatusView):
    action = "archive"


class ReactivateCustomerView(CustomerStatusView):
    action = "reactivate"
