import base64
import hashlib
import hmac


def verify_signature(channel_secret: str, body: bytes, signature: str) -> bool:
    """驗證 LINE webhook 的 X-Line-Signature（以頻道密鑰對原始 body 做 HMAC-SHA256 再 Base64）。"""
    digest = hmac.new(channel_secret.encode("utf-8"), body, hashlib.sha256).digest()
    expected = base64.b64encode(digest).decode("ascii")
    return hmac.compare_digest(expected, signature)
