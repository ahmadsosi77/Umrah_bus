from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import APIException, NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..models import AgentMembership, Company
from ..permissions import IsCompanyAdmin
from ..membership_serializers import EmptyActionSerializer, MembershipManagementSerializer, RejectMembershipSerializer
from ..serializers import AgentMembershipSerializer
from users.permissions import IsAgent


class Conflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "business_conflict"
    default_detail = "لا يمكن تنفيذ هذا الإجراء على حالة العضوية الحالية."


class JoinCompanyView(GenericAPIView):
    permission_classes = [IsAgent]
    serializer_class = AgentMembershipSerializer

    def post(self, request, company_id):
        company = Company.objects.filter(pk=company_id, is_active=True).first()
        if not company:
            raise NotFound()
        with transaction.atomic():
            membership = AgentMembership.objects.select_for_update().filter(company=company, agent=request.user).first()
            if membership is None:
                try:
                    membership = AgentMembership.objects.create(company=company, agent=request.user)
                except IntegrityError as error:
                    raise Conflict() from error
            elif membership.status == AgentMembership.Status.REJECTED:
                membership.status = AgentMembership.Status.PENDING
                membership.requested_at = timezone.now()
                membership.reviewed_at = None
                membership.reviewed_by = None
                membership.rejection_reason = ""
                membership.save()
            else:
                raise Conflict()
        return Response(self.get_serializer(membership).data, status=status.HTTP_201_CREATED)


class MembershipListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = MembershipManagementSerializer
    queryset = AgentMembership.objects.none()

    def get_queryset(self):
        user = self.request.user
        if getattr(self, "swagger_fake_view", False) or not user.is_authenticated:
            return AgentMembership.objects.none()
        if user.role == "agent":
            queryset = AgentMembership.objects.filter(agent=user)
        elif user.role == "admin":
            staff = getattr(user, "company_staff", None)
            if not staff or not staff.is_active or not staff.company.is_active:
                return AgentMembership.objects.none()
            queryset = AgentMembership.objects.filter(company_id=staff.company_id)
        else:
            return AgentMembership.objects.none()
        status_filter = self.request.query_params.get("status")
        if status_filter in AgentMembership.Status.values:
            queryset = queryset.filter(status=status_filter)
        search = self.request.query_params.get("search", "").strip()
        if user.role == "admin" and search:
            queryset = queryset.filter(agent__name__icontains=search) | queryset.filter(agent__full_name__icontains=search)
        return queryset.select_related("company", "agent", "reviewed_by").order_by("-requested_at")


class MembershipDetailView(RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = MembershipManagementSerializer
    queryset = AgentMembership.objects.none()

    def get_queryset(self):
        user = self.request.user
        if getattr(self, "swagger_fake_view", False) or not user.is_authenticated:
            return AgentMembership.objects.none()
        if user.role == "agent":
            return AgentMembership.objects.filter(agent=user).select_related("company", "agent", "reviewed_by")
        if user.role == "admin":
            staff = getattr(user, "company_staff", None)
            if staff and staff.is_active and staff.company.is_active:
                return AgentMembership.objects.filter(company_id=staff.company_id).select_related("company", "agent", "reviewed_by")
        return AgentMembership.objects.none()


class MembershipActionView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EmptyActionSerializer
    action = ""

    def post(self, request, pk):
        action = self.action
        if action == "withdraw":
            if request.user.role != "agent" or not request.user.is_active:
                raise NotFound()
        elif request.user.role != "admin" or not IsCompanyAdmin().has_permission(request, self):
            raise NotFound()

        with transaction.atomic():
            membership = AgentMembership.objects.select_for_update().select_related("company", "agent").filter(pk=pk).first()
            if not membership:
                raise NotFound()
            if action == "withdraw":
                if membership.agent_id != request.user.pk or membership.status != AgentMembership.Status.PENDING:
                    raise NotFound()
                membership.delete()
                return Response(status=status.HTTP_204_NO_CONTENT)

            if membership.company_id != request.user.company_staff.company_id:
                raise NotFound()
            if action == "approve" and membership.status == AgentMembership.Status.PENDING:
                membership.status = AgentMembership.Status.APPROVED
                membership.rejection_reason = ""
            elif action == "reject" and membership.status == AgentMembership.Status.PENDING:
                serializer = RejectMembershipSerializer(data=request.data)
                serializer.is_valid(raise_exception=True)
                membership.status = AgentMembership.Status.REJECTED
                membership.rejection_reason = serializer.validated_data["reason"]
            elif action == "suspend" and membership.status == AgentMembership.Status.APPROVED:
                membership.status = AgentMembership.Status.SUSPENDED
            elif action == "reactivate" and membership.status == AgentMembership.Status.SUSPENDED:
                membership.status = AgentMembership.Status.APPROVED
            else:
                raise Conflict()

            membership.reviewed_by = request.user
            membership.reviewed_at = timezone.now()
            membership.save()
        return Response(MembershipManagementSerializer(membership).data)


class ApproveMembershipView(MembershipActionView):
    action = "approve"


class RejectMembershipView(MembershipActionView):
    action = "reject"
    serializer_class = RejectMembershipSerializer


class SuspendMembershipView(MembershipActionView):
    action = "suspend"


class ReactivateMembershipView(MembershipActionView):
    action = "reactivate"


class WithdrawMembershipView(MembershipActionView):
    action = "withdraw"
