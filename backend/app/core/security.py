import base64
import hashlib
import hmac
import json
import os
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.config import settings


class TokenError(ValueError):
    pass


def utcnow() -> datetime:
    return datetime.now(UTC)


def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def hash_password(plain: str) -> str:
    salt = os.urandom(16)
    derived = hashlib.scrypt(plain.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=64)
    return f"scrypt$16384$8$1${_b64encode(salt)}${_b64encode(derived)}"


def verify_password(plain: str, encoded: str) -> bool:
    try:
        scheme, n, r, p, salt_text, expected_text = encoded.split("$", 5)
        if scheme != "scrypt":
            return False
        salt = _b64decode(salt_text)
        expected = _b64decode(expected_text)
        derived = hashlib.scrypt(
            plain.encode("utf-8"),
            salt=salt,
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(expected),
        )
        return hmac.compare_digest(derived, expected)
    except (ValueError, TypeError):
        return False


def hash_token_identifier(identifier: str) -> str:
    return hashlib.sha256(identifier.encode("utf-8")).hexdigest()


def _encode_token(payload: dict[str, Any]) -> str:
    header = {"alg": settings.ALGORITHM, "typ": "JWT"}
    serializable = payload.copy()
    for key in ("exp", "iat"):
        value = serializable.get(key)
        if isinstance(value, datetime):
            serializable[key] = int(value.timestamp())
    signing_input = (
        f"{_b64encode(json.dumps(header, separators=(',', ':')).encode())}."
        f"{_b64encode(json.dumps(serializable, separators=(',', ':')).encode())}"
    )
    signature = hmac.new(
        settings.SECRET_KEY.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256
    ).digest()
    return f"{signing_input}.{_b64encode(signature)}"


def create_access_token(subject: str) -> str:
    now = utcnow()
    return _encode_token(
        {
            "sub": subject,
            "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            "iat": now,
            "jti": str(uuid.uuid4()),
            "type": "access",
        }
    )


def create_refresh_token(user_id: str) -> tuple[str, str, datetime]:
    now = utcnow()
    jti = secrets.token_urlsafe(32)
    expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    token = _encode_token(
        {
            "sub": user_id,
            "exp": expires_at,
            "iat": now,
            "jti": jti,
            "type": "refresh",
        }
    )
    return token, jti, expires_at


def decode_token(token: str) -> dict[str, Any]:
    try:
        header_text, payload_text, signature_text = token.split(".")
        signing_input = f"{header_text}.{payload_text}"
        expected = hmac.new(
            settings.SECRET_KEY.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256
        ).digest()
        if not hmac.compare_digest(expected, _b64decode(signature_text)):
            raise TokenError("Invalid token signature")
        header = json.loads(_b64decode(header_text))
        if header.get("alg") != settings.ALGORITHM:
            raise TokenError("Unexpected signing algorithm")
        payload: dict[str, Any] = json.loads(_b64decode(payload_text))
        if not isinstance(payload, dict):
            raise TokenError("Invalid token")
        if int(payload.get("exp", 0)) <= int(utcnow().timestamp()):
            raise TokenError("Token expired")
        return payload
    except (ValueError, TypeError, json.JSONDecodeError, KeyError) as exc:
        if isinstance(exc, TokenError):
            raise
        raise TokenError("Invalid token") from exc
