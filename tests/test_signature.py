import base64
import hashlib
import hmac

from message_masterr.signature import verify_signature


def sign(secret: str, body: bytes) -> str:
    return base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest()).decode()


def test_valid_signature():
    body = '{"events":[]}'.encode()
    assert verify_signature("secret", body, sign("secret", body))


def test_invalid_signature():
    body = b'{"events":[]}'
    assert not verify_signature("secret", body, sign("other", body))
    assert not verify_signature("secret", body, "")
