import logging

from django.conf import settings
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .tokens import email_verification_token, password_recovery_token

logger = logging.getLogger(__name__)


def send_verification_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = email_verification_token.make_token(user)
    link = f"{settings.FRONTEND_BASE_URL}/verify-email?uid={uid}&token={token}"
    _send(user, "Verify your Umrah Bus email", f"Open this link to verify your account: {link}")


def send_password_reset_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = password_recovery_token.make_token(user)
    link = f"{settings.FRONTEND_BASE_URL}/reset-password?uid={uid}&token={token}"
    _send(user, "Reset your Umrah Bus password", f"Open this link to reset your password: {link}")


def _send(user, subject, body):
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)
    except Exception:
        logger.warning("Account email delivery failed for user id %s", user.pk)
