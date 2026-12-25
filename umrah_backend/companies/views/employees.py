from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from rest_framework import status
from rest_framework.exceptions import APIException, NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListCreateAPIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from users.emails import send_password_reset_email
from users.views.authentication import revoke_refresh_tokens
from ..models import CompanyStaff
from ..permissions import IsCompanyAdmin
from ..employee_serializers import EmployeeCreateSerializer, EmployeeSerializer, EmployeeUpdateSerializer
from ..membership_serializers import EmptyActionSerializer

User = get_user_model()


class EmployeeConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "employee_conflict"
    default_detail = "تعذر إنشاء الموظف بهذه البيانات. تحقق من الاسم والبريد ورقم الهاتف."


class EmployeeListCreateView(ListCreateAPIView):
    permission_classes = [IsCompanyAdmin]
    serializer_class = EmployeeSerializer
    queryset = CompanyStaff.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return CompanyStaff.objects.none()
        company_id = self.request.user.company_staff.company_id
        queryset = CompanyStaff.objects.filter(company_id=company_id, user__role="user").select_related("user")
        active = self.request.query_params.get("is_active")
        if active in {"true", "false"}:
            queryset = queryset.filter(user__is_active=(active == "true"))
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(user__name__icontains=search) | Q(user__full_name__icontains=search) | Q(user__email__icontains=search)
            )
        return queryset.order_by("user__name")

    @extend_schema(request=EmployeeCreateSerializer, responses=EmployeeSerializer)
    def post(self, request):
        serializer = EmployeeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    name=data["name"],
                    full_name=data["full_name"],
                    email=data["email"],
                    phone=data["phone"],
                    password=None,
                    role=User.Role.USER,
                    is_active=True,
                    is_staff=False,
                    is_superuser=False,
                    email_verified=True,
                )
                staff = CompanyStaff.objects.create(company=request.user.company_staff.company, user=user)
        except (DjangoValidationError, IntegrityError) as error:
            raise EmployeeConflict() from error
        user.password_reset_nonce = User._meta.get_field("password_reset_nonce").default()
        user.save(update_fields=["password_reset_nonce"])
        send_password_reset_email(user)
        return Response(EmployeeSerializer(staff).data, status=status.HTTP_201_CREATED)


class EmployeeDetailView(GenericAPIView):
    permission_classes = [IsCompanyAdmin]
    serializer_class = EmployeeSerializer
    queryset = CompanyStaff.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return CompanyStaff.objects.none()
        return CompanyStaff.objects.filter(
            company_id=self.request.user.company_staff.company_id,
            user__role="user",
        ).select_related("user")

    def get(self, request, pk):
        staff = self.get_queryset().filter(pk=pk).first()
        if not staff:
            raise NotFound()
        return Response(self.get_serializer(staff).data)

    @extend_schema(request=EmployeeUpdateSerializer, responses=EmployeeSerializer)
    def patch(self, request, pk):
        staff = self.get_queryset().filter(pk=pk).first()
        if not staff:
            raise NotFound()
        serializer = EmployeeUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        for field, value in serializer.validated_data.items():
            setattr(staff.user, field, value)
        if serializer.validated_data:
            try:
                staff.user.save()
            except DjangoValidationError as error:
                raise ValidationError(error.message_dict) from error
        return Response(EmployeeSerializer(staff).data)


class EmployeeStatusView(GenericAPIView):
    permission_classes = [IsCompanyAdmin]
    serializer_class = EmptyActionSerializer
    action = ""

    def post(self, request, pk):
        staff = CompanyStaff.objects.filter(
            pk=pk,
            company_id=request.user.company_staff.company_id,
            user__role="user",
        ).select_related("user").first()
        if not staff:
            raise NotFound()
        activate = self.action == "activate"
        if staff.user.is_active == activate and staff.is_active == activate:
            raise EmployeeConflict()
        send_setup_email = False
        with transaction.atomic():
            staff.user.is_active = activate
            update_fields = ["is_active"]
            if not activate:
                staff.user.set_unusable_password()
                update_fields.append("password")
            elif not staff.user.has_usable_password():
                staff.user.password_reset_nonce = User._meta.get_field("password_reset_nonce").default()
                update_fields.append("password_reset_nonce")
                send_setup_email = True
            staff.user.save(update_fields=update_fields)
            staff.is_active = activate
            staff.save(update_fields=["is_active", "updated_at"])
            if not activate:
                revoke_refresh_tokens(staff.user)
        if send_setup_email:
            send_password_reset_email(staff.user)
        return Response(EmployeeSerializer(staff).data)


class ActivateEmployeeView(EmployeeStatusView):
    action = "activate"


class DeactivateEmployeeView(EmployeeStatusView):
    action = "deactivate"
