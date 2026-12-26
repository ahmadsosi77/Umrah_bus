from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListCreateAPIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from companies.models import AgentMembership
from companies.models import Company
from customers.models import Customer
from .models import TravelRequest, TravelRequestCustomer
from .serializers import AddCustomerSerializer, TravelRequestSerializer, TravelRequestWriteSerializer


def _staff_company(user):
    staff = getattr(user, "company_staff", None)
    if staff and staff.is_active and staff.company.is_active:
        return staff.company
    return None


def _agent_company(user, company_id):
    if not company_id:
        raise ValidationError({"company_id": "حدد الشركة المطلوبة."})
    membership = AgentMembership.objects.filter(agent=user, company_id=company_id, status="approved", company__is_active=True).select_related("company").first()
    if not membership:
        raise NotFound()
    return membership.company


class TravelRequestListCreateView(ListCreateAPIView):
    serializer_class = TravelRequestSerializer
    queryset = TravelRequest.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return TravelRequest.objects.none()
        user = self.request.user
        if user.role == "agent":
            qs = TravelRequest.objects.filter(agent=user, company__is_active=True)
            company_id = self.request.query_params.get("company_id")
            if company_id:
                _agent_company(user, company_id)
                qs = qs.filter(company_id=company_id)
        else:
            company = _staff_company(user)
            qs = TravelRequest.objects.filter(company=company) if company else TravelRequest.objects.none()
            agent_id = self.request.query_params.get("agent_id")
            if agent_id: qs = qs.filter(agent_id=agent_id)
        customer_id = self.request.query_params.get("customer_id")
        if customer_id:
            customer_id = serializers.UUIDField().run_validation(customer_id)
            qs = qs.filter(travelers__customer_id=customer_id)
        search = self.request.query_params.get("search", "").strip()
        if search: qs = qs.filter(request_number__icontains=search)
        for field in ("status", "contract_id", "departure_date", "return_date"):
            value = self.request.query_params.get(field)
            if value: qs = qs.filter(**{field: value})
        return qs.select_related("company", "agent", "contract").prefetch_related("travelers")

    @extend_schema(request=TravelRequestWriteSerializer, responses={201: TravelRequestSerializer})
    def post(self, request, *args, **kwargs):
        if request.user.role != "agent":
            raise NotFound()
        serializer = TravelRequestWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        company = _agent_company(request.user, data.pop("company_id", None))
        contract_id = data.pop("contract_id", None)
        if contract_id:
            from contracts.models import Contract
            contract = Contract.objects.filter(pk=contract_id, company=company).first()
            if not contract: raise NotFound()
        else: contract = None
        obj = TravelRequest.objects.create(company=company, agent=request.user, contract=contract, **data)
        return Response(TravelRequestSerializer(obj).data, status=status.HTTP_201_CREATED)


class TravelRequestDetailView(GenericAPIView):
    serializer_class = TravelRequestSerializer
    queryset = TravelRequest.objects.none()

    def get_object(self, pk):
        user = self.request.user
        if user.role == "agent":
            qs = TravelRequest.objects.filter(pk=pk, agent=user, company__is_active=True)
            if not user.agent_memberships.filter(company_id=qs.values("company_id").first().get("company_id") if qs.exists() else None, status="approved").exists():
                raise NotFound()
        else:
            company = _staff_company(user)
            qs = TravelRequest.objects.filter(pk=pk, company=company) if company else TravelRequest.objects.none()
        obj = qs.select_related("company", "agent", "contract").prefetch_related("travelers").first()
        if not obj: raise NotFound()
        return obj

    def get(self, request, pk):
        return Response(TravelRequestSerializer(self.get_object(pk)).data)

    @extend_schema(request=TravelRequestWriteSerializer, responses=TravelRequestSerializer)
    @transaction.atomic
    def patch(self, request, pk):
        obj = self.get_object(pk)
        obj = TravelRequest.objects.select_for_update(of=("self",)).get(pk=obj.pk)
        if request.user.role != "agent" or obj.status != TravelRequest.Status.DRAFT:
            raise ValidationError({"status": "يمكن تعديل المسودات الخاصة بك فقط."})
        company = Company.objects.select_for_update().get(pk=obj.company_id)
        if not company.is_active or not AgentMembership.objects.select_for_update().filter(agent=request.user, company=company, status="approved").exists():
            raise NotFound()
        serializer = TravelRequestWriteSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        company_id = data.pop("company_id", None)
        if company_id and str(company_id) != str(obj.company_id): raise NotFound()
        contract_id = data.pop("contract_id", None)
        if "contract_id" in serializer.validated_data:
            if contract_id:
                from contracts.models import Contract
                contract = Contract.objects.filter(pk=contract_id, company=obj.company).first()
                if not contract: raise NotFound()
            else: contract = None
            obj.contract = contract
        for field, value in data.items(): setattr(obj, field, value)
        try: obj.save()
        except DjangoValidationError as error: raise ValidationError(error.message_dict) from error
        return Response(TravelRequestSerializer(obj).data)


class TravelRequestCustomersView(GenericAPIView):
    serializer_class = AddCustomerSerializer
    queryset = TravelRequest.objects.none()

    def get_request(self, pk, lock=False):
        view = TravelRequestDetailView(); view.request = self.request
        obj = view.get_object(pk)
        if lock:
            obj = TravelRequest.objects.select_for_update(of=("self",)).select_related("company", "contract").get(pk=obj.pk)
        return obj

    def get(self, request, pk):
        obj = self.get_request(pk)
        links = obj.travelers.select_related("customer").all()
        return Response([{"id": str(link.customer_id), "full_name": link.snapshot.get("full_name", link.customer.full_name), "date_of_birth": link.snapshot.get("date_of_birth") if obj.status == TravelRequest.Status.SUBMITTED else link.customer.date_of_birth, "nationality": link.snapshot.get("nationality", link.customer.nationality), "passport_id": str(link.passport_id) if link.passport_id else None, "passport_document_id": str(link.passport_document_id) if link.passport_document_id else None, "created_at": link.created_at} for link in links])

    @extend_schema(request=AddCustomerSerializer, responses={201: dict})
    @transaction.atomic
    def post(self, request, pk):
        obj = self.get_request(pk, lock=True)
        if request.user.role != "agent" or obj.status != TravelRequest.Status.DRAFT: raise NotFound()
        serializer = AddCustomerSerializer(data=request.data); serializer.is_valid(raise_exception=True)
        customer = Customer.objects.filter(pk=serializer.validated_data["customer_id"], company=obj.company, is_active=True).first()
        if not customer or (customer.agent_id and customer.agent_id != request.user.pk): raise NotFound()
        try:
            with transaction.atomic():
                link = TravelRequestCustomer.objects.create(travel_request=obj, customer=customer)
        except IntegrityError as error:
            raise ValidationError({"customer_id": "هذا المسافر مضاف مسبقاً."}) from error
        except DjangoValidationError as error:
            raise ValidationError({"customer_id": "هذا المسافر مضاف مسبقاً."}) from error
        return Response({"customer_id": str(link.customer_id)}, status=status.HTTP_201_CREATED)



class RemoveTravelRequestCustomerView(GenericAPIView):
    serializer_class = AddCustomerSerializer
    queryset = TravelRequest.objects.none()

    def get_request(self, pk):
        view = TravelRequestDetailView(); view.request = self.request
        obj = view.get_object(pk)
        return TravelRequest.objects.select_for_update().get(pk=obj.pk)

    @transaction.atomic
    def delete(self, request, pk, customer_id):
        obj = self.get_request(pk)
        if request.user.role != "agent" or obj.status != TravelRequest.Status.DRAFT: raise NotFound()
        deleted, _ = TravelRequestCustomer.objects.filter(travel_request=obj, customer_id=customer_id).delete()
        if not deleted: raise NotFound()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SubmitTravelRequestView(GenericAPIView):
    serializer_class = TravelRequestSerializer
    queryset = TravelRequest.objects.none()

    @transaction.atomic
    def post(self, request, pk):
        if request.user.role != "agent": raise NotFound()
        obj = TravelRequest.objects.select_for_update(of=("self",)).select_related("contract", "company").filter(pk=pk, agent=request.user).first()
        if not obj: raise NotFound()
        if obj.status != TravelRequest.Status.DRAFT: raise ValidationError({"status": "تم تقديم هذا الطلب مسبقاً."})
        membership = AgentMembership.objects.select_for_update().filter(agent=request.user, company=obj.company, status="approved", company__is_active=True).first()
        if not membership: raise NotFound()
        company = Company.objects.select_for_update().get(pk=obj.company_id)
        if not company.is_active: raise NotFound()
        if obj.contract_id:
            from contracts.models import Contract
            obj.contract = Contract.objects.select_for_update().get(pk=obj.contract_id)
        missing = []
        today = timezone.localdate()
        if not obj.contract_id: missing.append("contract")
        elif not obj.contract.is_active or obj.contract.end_date < today: missing.append("contract")
        if not obj.departure_date or obj.departure_date < today: missing.append("departure_date")
        if not obj.return_date or (obj.departure_date and obj.return_date < obj.departure_date): missing.append("return_date")
        if obj.contract_id and obj.departure_date and obj.return_date and (obj.departure_date < obj.contract.start_date or obj.return_date > obj.contract.end_date): missing.append("contract_date_coverage")
        links = list(obj.travelers.select_for_update().select_related("customer"))
        if not links: missing.append("travelers")
        customer_ids = [link.customer_id for link in links]
        locked_customers = {customer.pk: customer for customer in Customer.objects.select_for_update().filter(pk__in=customer_ids).order_by("pk")}
        for link in links:
            if link.customer_id not in locked_customers or not locked_customers[link.customer_id].is_active:
                missing.append(f"customer_inactive:{link.customer_id}")
        from passports.models import Passport, PassportDocument
        passport_ids = [link.passport_id for link in links if link.passport_id]
        document_ids = [link.passport_document_id for link in links if link.passport_document_id]
        list(Passport.objects.select_for_update(of=("self",)).filter(pk__in=passport_ids).order_by("pk"))
        list(PassportDocument.objects.select_for_update(of=("self",)).filter(pk__in=document_ids).order_by("pk"))
        for link in links:
            if not link.passport_id or not link.passport_document_id or not link.passport_document.private_file or not link.passport_document.private_file.storage.exists(link.passport_document.private_file.name):
                missing.append(f"passport_document:{link.customer_id}")
            elif link.passport.issue_date and link.passport.issue_date > today:
                missing.append(f"passport_issue_date:{link.customer_id}")
            elif link.passport.expiry_date and obj.departure_date and link.passport.expiry_date < obj.departure_date:
                missing.append(f"passport_expiry_date:{link.customer_id}")
        if missing: raise ValidationError({"missing": missing, "detail": "أكمل متطلبات الطلب قبل التقديم."})
        for link in links:
            if not link.snapshot:
                link.snapshot = {"full_name": link.customer.full_name, "nationality": link.customer.nationality, "date_of_birth": link.customer.date_of_birth.isoformat() if link.customer.date_of_birth else None, "gender": link.customer.gender, "phone": link.customer.phone, "email": link.customer.email, "passport_id": str(link.passport_id), "passport_number": link.passport.passport_number, "issuing_country": link.passport.issuing_country, "passport_document_id": str(link.passport_document_id)}
                link.save(update_fields=["snapshot", "updated_at"])
        obj.status = TravelRequest.Status.SUBMITTED
        obj.submitted_at = timezone.now()
        obj.save(update_fields=["status", "submitted_at", "updated_at"])
        return Response(TravelRequestSerializer(obj).data)
