from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class VersionedTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["auth_version"] = user.auth_version
        return token


class VersionedJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        token_version = validated_token.get("auth_version")
        if not isinstance(token_version, int) or isinstance(token_version, bool):
            raise AuthenticationFailed("Token authentication version is invalid.", code="invalid_token")
        if token_version != user.auth_version:
            raise AuthenticationFailed("Token has expired.", code="token_not_valid")
        return user
