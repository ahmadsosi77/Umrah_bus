from django.contrib.auth.tokens import PasswordResetTokenGenerator


class PasswordRecoveryTokenGenerator(PasswordResetTokenGenerator):
    key_salt = "users.tokens.PasswordRecoveryTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        return f"{user.pk}{user.password}{user.last_login}{timestamp}{user.password_reset_nonce}{user.email}"


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    key_salt = "users.tokens.EmailVerificationTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        return f"{user.pk}{timestamp}{user.email}{user.email_verified}{user.email_verification_nonce}"


password_recovery_token = PasswordRecoveryTokenGenerator()
email_verification_token = EmailVerificationTokenGenerator()
