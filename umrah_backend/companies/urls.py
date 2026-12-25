from django.urls import path

from .views.agents import (
    ApproveMembershipView,
    JoinCompanyView,
    MembershipDetailView,
    MembershipListView,
    ReactivateMembershipView,
    RejectMembershipView,
    SuspendMembershipView,
    WithdrawMembershipView,
)
from .views.companies import CompanyDetailView, CompanyListView, MyCompanyView, MyMembershipsView
from .views.employees import (
    ActivateEmployeeView,
    DeactivateEmployeeView,
    EmployeeDetailView,
    EmployeeListCreateView,
)

urlpatterns = [
    path("my-company/", MyCompanyView.as_view(), name="my-company"),
    path("my-memberships/", MyMembershipsView.as_view(), name="my-memberships"),
    path("memberships/", MembershipListView.as_view(), name="membership-list"),
    path("memberships/<uuid:pk>/", MembershipDetailView.as_view(), name="membership-detail"),
    path("memberships/<uuid:pk>/approve/", ApproveMembershipView.as_view(), name="membership-approve"),
    path("memberships/<uuid:pk>/reject/", RejectMembershipView.as_view(), name="membership-reject"),
    path("memberships/<uuid:pk>/suspend/", SuspendMembershipView.as_view(), name="membership-suspend"),
    path("memberships/<uuid:pk>/reactivate/", ReactivateMembershipView.as_view(), name="membership-reactivate"),
    path("memberships/<uuid:pk>/withdraw/", WithdrawMembershipView.as_view(), name="membership-withdraw"),
    path("employees/", EmployeeListCreateView.as_view(), name="employee-list"),
    path("employees/<uuid:pk>/", EmployeeDetailView.as_view(), name="employee-detail"),
    path("employees/<uuid:pk>/activate/", ActivateEmployeeView.as_view(), name="employee-activate"),
    path("employees/<uuid:pk>/deactivate/", DeactivateEmployeeView.as_view(), name="employee-deactivate"),
    path("<uuid:company_id>/join/", JoinCompanyView.as_view(), name="company-join"),
    path("", CompanyListView.as_view(), name="company-list"),
    path("<uuid:pk>/", CompanyDetailView.as_view(), name="company-detail"),
]
