from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from uuid import UUID
from django.utils import timezone
from datetime import timedelta
from django.utils.dateparse import parse_date
from rest_framework import status
from rest_framework.exceptions import APIException, NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListCreateAPIView, ListAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from companies.models import AgentMembership
from companies.permissions import IsCompanyAdmin
from ..serializers import AgentContractSerializer, ContractSerializer, ContractWriteSerializer
from ..models import Contract


class ContractConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "contract_conflict"
    default_detail = "يوجد عقد بهذا الرقم في الشركة."


def _company_for_staff(user):
    staff = getattr(user, "company_staff", None)
    if not staff or not staff.is_active or not staff.company.is_active:
        return None
    return staff.company


def _date_params(request):
    departure_text = request.query_params.get("departure_date")
    return_text = request.query_params.get("return_date")
    departure = parse_date(departure_text) if departure_text else None
    returning = parse_date(return_text) if return_text else None
    if departure_text and not departure or return_text and not returning:
        raise ValidationError({"date": "استخدم التاريخ بصيغة YYYY-MM-DD."})
    if departure and returning and returning < departure:
        raise ValidationError({"return_date": "يجب ألا يسبق تاريخ العودة تاريخ السفر."})
    return departure, returning


def _filter_contracts(queryset, request, agent=False):
    active = request.query_params.get("is_active")
    if active in {"true", "false"} and not agent:
        queryset = queryset.filter(is_active=(active == "true"))
    search = request.query_params.get("search", "").strip()
    if search:
        queryset = queryset.filter(contract_number__icontains=search) | queryset.filter(title__icontains=search)
    start, end = _date_params(request)
    if start:
        queryset = queryset.filter(start_date__lte=start, end_date__gte=start)
    if end:
        queryset = queryset.filter(start_date__lte=end, end_date__gte=end)
    if agent:
        queryset = queryset.filter(is_active=True, end_date__gte=timezone.localdate())
    if request.query_params.get("expiring") == "true":
        today = timezone.localdate()
        return queryset.filter(is_active=True, end_date__range=(today, today + timedelta(days=30))).select_related("company", "created_by").order_by("end_date", "contract_number")
    return queryset.select_related("company", "created_by").order_by("-start_date", "contract_number")


class ContractListCreateView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ContractSerializer
    queryset = Contract.objects.none()
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return Contract.objects.none()
        user = self.request.user
        if user.role == "agent":
            companies = AgentMembership.objects.filter(
                agent=user, status=AgentMembership.Status.APPROVED, company__is_active=True,
            ).values("company_id")
            queryset = Contract.objects.filter(company_id__in=companies)
            return _filter_contracts(queryset, self.request, agent=True)
        company = _company_for_staff(user) if user.role in {"admin", "user"} else None
        if not company:
            return Contract.objects.none()
        return _filter_contracts(Contract.objects.filter(company=company), self.request)

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ContractWriteSerializer
        if self.request.user.is_authenticated and self.request.user.role == "agent":
            return AgentContractSerializer
        return ContractSerializer

    def perform_create(self, serializer):
        company = _company_for_staff(self.request.user)
        if self.request.user.role != "admin" or not company:
            raise NotFound()
        number = serializer.validated_data["contract_number"].strip()
        if Contract.objects.filter(company=company, contract_number=number).exists():
            raise ContractConflict()
        try:
            with transaction.atomic():
                serializer.save(company=company, created_by=self.request.user)
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict) from error
        except IntegrityError as error:
            raise ContractConflict() from error

    @extend_schema(request=ContractWriteSerializer, responses={201: ContractSerializer})
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(ContractSerializer(serializer.instance, context=self.get_serializer_context()).data, status=201)


class ContractDetailView(RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ContractSerializer
    queryset = Contract.objects.none()
    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return Contract.objects.none()
        user = self.request.user
        if user.role == "agent":
            companies = AgentMembership.objects.filter(
                agent=user, status=AgentMembership.Status.APPROVED, company__is_active=True,
            ).values("company_id")
            return Contract.objects.filter(company_id__in=companies, is_active=True).select_related("company", "created_by")
        company = _company_for_staff(user) if user.role in {"admin", "user"} else None
        if not company:
            return Contract.objects.none()
        return Contract.objects.filter(company=company).select_related("company", "created_by")

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return ContractWriteSerializer
        if self.request.user.is_authenticated and self.request.user.role == "agent":
            return AgentContractSerializer
        return ContractSerializer

    def perform_update(self, serializer):
        if self.request.user.role != "admin":
            raise NotFound()
        number = serializer.validated_data.get("contract_number", serializer.instance.contract_number).strip()
        if Contract.objects.filter(company=serializer.instance.company, contract_number=number).exclude(pk=serializer.instance.pk).exists():
            raise ContractConflict()
        try:
            serializer.save()
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict) from error
        except IntegrityError as error:
            raise ContractConflict() from error

    @extend_schema(request=ContractWriteSerializer, responses=ContractSerializer)
    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = ContractWriteSerializer(instance, data=request.data, partial=True, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(ContractSerializer(instance, context=self.get_serializer_context()).data)


class AvailableContractListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AgentContractSerializer
    queryset = Contract.objects.none()
    http_method_names = ["get", "head", "options"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return Contract.objects.none()
        user = self.request.user
        company_id = self.request.query_params.get("company_id")
        if user.role == "agent":
            if not company_id:
                raise ValidationError({"company_id": "حدد الشركة المطلوبة."})
            try:
                company_id = UUID(company_id)
            except (TypeError, ValueError) as error:
                raise ValidationError({"company_id": "معرّف الشركة غير صالح."}) from error
            membership = AgentMembership.objects.filter(
                agent=user,
                company_id=company_id,
                status=AgentMembership.Status.APPROVED,
                company__is_active=True,
            ).first()
            if not membership:
                raise NotFound()
            company = membership.company
        elif user.role in {"admin", "user"}:
            company = _company_for_staff(user)
            if not company or company_id and str(company.pk) != company_id:
                raise NotFound()
        else:
            raise NotFound()
        queryset = Contract.objects.filter(company=company, is_active=True, end_date__gte=timezone.localdate())
        return _filter_contracts(queryset, self.request, agent=True)


class ContractStatusView(GenericAPIView):
    permission_classes = [IsCompanyAdmin]
    serializer_class = ContractSerializer
    queryset = Contract.objects.none()
    action = ""

    def post(self, request, pk):
        company = _company_for_staff(request.user)
        contract = Contract.objects.filter(pk=pk, company=company).first() if company else None
        if not contract:
            raise NotFound()
        active = self.action == "activate"
        if contract.is_active == active:
            raise ContractConflict()
        contract.is_active = active
        contract.save(update_fields=["is_active", "updated_at"])
        return Response(ContractSerializer(contract, context={"request": request}).data)


class ActivateContractView(ContractStatusView):
    action = "activate"


class DeactivateContractView(ContractStatusView):
    action = "deactivate"
