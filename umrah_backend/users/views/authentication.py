from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from ..emails import send_password_reset_email, send_verification_email
from ..tokens import email_verification_token, password_recovery_token
from ..serializers import (
    AccountTokenSerializer,
    PasswordChangeSerializer,
    PasswordResetRequestSerializer,
    PasswordResetSerializer,
    ProfileSerializer,
    RegistrationSerializer,
    UserSerializer,
    VerifyEmailSerializer,
)

User = get_user_model()


class AgentRegistrationView(GenericAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        send_verification_email(user)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class BusTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        if not self.user.email_verified:
            raise AuthenticationFailed("يرجى التحقق من البريد الإلكتروني أولاً.", code="email_not_verified")
        return data


def browser_request(request):
    return request.headers.get("X-Bus-Session") == "browser"


def browser_tokens(data):
    response = Response({"access": data["access"]})
    response["Cache-Control"] = "no-store"
    if "refresh" in data:
        response.set_cookie(
            "bus_refresh", data["refresh"], path="/api/users/",
            secure=settings.SESSION_COOKIE_SECURE, httponly=True, samesite="Strict",
        )
    return response


class LoginView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        return browser_tokens(response.data) if browser_request(request) else response


    serializer_class = BusTokenObtainPairSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class ActiveUserTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        try:
            token = RefreshToken(attrs["refresh"])
        except TokenError as error:
            raise ValidationError({"refresh": "رمز التحديث غير صالح أو مستخدم."}) from error
        user = User.objects.filter(pk=token.get("user_id")).first()
        request = self.context.get("request")
        if request and browser_request(request) and request.headers.get("X-Bus-User") != str(token.get("user_id")):
            raise AuthenticationFailed("Session changed.")
        if not user or not user.is_active:
            raise AuthenticationFailed("الحساب غير نشط.", code="user_inactive")
        if not user.email_verified:
            raise AuthenticationFailed("يرجى التحقق من البريد الإلكتروني أولاً.", code="email_not_verified")
        return super().validate(attrs)


class RefreshView(TokenRefreshView):
    def finalize_response(self, request, response, *args, **kwargs):
        response=super().finalize_response(request,response,*args,**kwargs)
        if browser_request(request) and response.status_code >= 400:
            response.delete_cookie("bus_refresh",path="/api/users/",samesite="Strict")
            response["Cache-Control"]="no-store"
        return response

    def get_throttles(self):
        if browser_request(self.request):
            self.throttle_scope = "browser_refresh"
        return super().get_throttles()

    def post(self, request, *args, **kwargs):
        if not browser_request(request):
            return super().post(request, *args, **kwargs)
        serializer = self.get_serializer(data={"refresh": request.COOKIES.get("bus_refresh", "")})
        serializer.is_valid(raise_exception=True)
        return browser_tokens(serializer.validated_data)


    serializer_class = ActiveUserTokenRefreshSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(write_only=True)


class LogoutView(GenericAPIView):
    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        if browser_request(request):
            response.delete_cookie("bus_refresh", path="/api/users/", samesite="Strict")
        return response


    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        data = {"refresh": request.COOKIES.get("bus_refresh")} if browser_request(request) else request.data
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        try:
            token = RefreshToken(serializer.validated_data["refresh"])
            if str(token.get("user_id")) != str(request.user.pk):
                raise ValidationError({"refresh": "رمز التحديث لا يخص هذا الحساب."})
            token.blacklist()
        except TokenError as error:
            raise ValidationError({"refresh": "رمز التحديث غير صالح أو مستخدم."}) from error
        return Response(status=status.HTTP_204_NO_CONTENT)


def revoke_refresh_tokens(user):
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

    outstanding = OutstandingToken.objects.filter(user=user)
    for token in outstanding.iterator():
        BlacklistedToken.objects.get_or_create(token=token)


class ChangePasswordView(GenericAPIView):
    serializer_class = PasswordChangeSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=request.user.pk)
            user.set_password(serializer.validated_data["new_password"])
            user.password_reset_nonce = User._meta.get_field("password_reset_nonce").default()
            user.save(update_fields=["password", "password_reset_nonce"])
            revoke_refresh_tokens(user)
        return Response({"detail": "تم تغيير كلمة المرور."})


class ForgotPasswordView(GenericAPIView):
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "recovery"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = User.objects.normalize_email(serializer.validated_data["email"]).casefold()
        user = User.objects.filter(email=email, is_active=True).first()
        if user:
            user.password_reset_nonce = User._meta.get_field("password_reset_nonce").default()
            user.save(update_fields=["password_reset_nonce"])
            send_password_reset_email(user)
        return Response({"detail": "إذا كان الحساب موجوداً، ستصلك رسالة استعادة كلمة المرور."}, status=202)


class ResetPasswordView(GenericAPIView):
    serializer_class = PasswordResetSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "recovery"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=user.pk)
            if not password_recovery_token.check_token(user, serializer.validated_data["token"]):
                raise ValidationError({"token": "رابط استعادة كلمة المرور غير صالح أو منتهي."})
            user.set_password(serializer.validated_data["new_password"])
            user.password_reset_nonce = User._meta.get_field("password_reset_nonce").default()
            user.save(update_fields=["password", "password_reset_nonce"])
            revoke_refresh_tokens(user)
        return Response({"detail": "تم تحديث كلمة المرور."})


class VerifyEmailView(GenericAPIView):
    serializer_class = VerifyEmailSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "verification"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=user.pk)
            if user.email_verified or not email_verification_token.check_token(user, serializer.validated_data["token"]):
                raise ValidationError({"token": "رابط التحقق غير صالح أو منتهي."})
            user.email_verified = True
            user.email_verification_nonce = User._meta.get_field("email_verification_nonce").default()
            user.save(update_fields=["email_verified", "email_verification_nonce"])
        return Response({"detail": "تم التحقق من البريد الإلكتروني."})


class ResendVerificationView(GenericAPIView):
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "verification"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = User.objects.normalize_email(serializer.validated_data["email"]).casefold()
        user = User.objects.filter(email=email, is_active=True, email_verified=False).first()
        if user:
            user.email_verification_nonce = User._meta.get_field("email_verification_nonce").default()
            user.save(update_fields=["email_verification_nonce"])
            send_verification_email(user)
        return Response({"detail": "إذا كان التحقق مطلوباً، ستصلك رسالة جديدة."}, status=202)
