import json

import httpx
from fastapi.testclient import TestClient

from message_masterr.app import create_app
from message_masterr.line_api import LineClient
from test_signature import sign

SECRET = "test-secret"


class FakeLine:
    def __init__(self):
        self.replies = []

    def download_content(self, message_id):
        return f"content-{message_id}".encode()

    def reply_text(self, reply_token, text):
        self.replies.append((reply_token, text))


def post(client, payload, secret=SECRET):
    body = json.dumps(payload, ensure_ascii=False).encode()
    return client.post("/callback", content=body, headers={"X-Line-Signature": sign(secret, body)})


def event(message, reply_token="rt"):
    return {"type": "message", "timestamp": 1796920200000, "replyToken": reply_token, "message": message}


def setup(tmp_path):
    line = FakeLine()
    return TestClient(create_app(SECRET, line, tmp_path)), line


def test_rejects_bad_signature(tmp_path):
    client, _ = setup(tmp_path)
    assert post(client, {"events": []}, secret="wrong").status_code == 400


def test_webhook_verification_with_no_events(tmp_path):
    client, _ = setup(tmp_path)
    assert post(client, {"destination": "x", "events": []}).status_code == 200


def test_saves_forwarded_file_and_replies(tmp_path):
    client, line = setup(tmp_path)
    msg = {"type": "file", "id": "1001", "fileName": "估驗計價單.pdf", "fileSize": 10}
    assert post(client, {"events": [event(msg)]}).status_code == 200
    saved = tmp_path / "2026-12-11" / "pdf" / "1001_估驗計價單.pdf"
    assert saved.read_bytes() == b"content-1001"
    assert line.replies == [("rt", "已收到PDF：估驗計價單.pdf")]


def test_saves_image(tmp_path):
    client, line = setup(tmp_path)
    msg = {"type": "image", "id": "2002", "contentProvider": {"type": "line"}}
    post(client, {"events": [event(msg)]})
    assert (tmp_path / "2026-12-11" / "image" / "2002_照片.jpg").exists()
    assert line.replies == [("rt", "已收到圖片：照片.jpg")]


def test_ignores_text_and_external_images(tmp_path):
    client, line = setup(tmp_path)
    events = [
        event({"type": "text", "id": "1", "text": "hi"}),
        event({"type": "image", "id": "2", "contentProvider": {"type": "external", "originalContentUrl": "https://x"}}),
        {"type": "follow", "timestamp": 1796920200000, "replyToken": "r"},
    ]
    assert post(client, {"events": events}).status_code == 200
    assert list(tmp_path.iterdir()) == []
    assert line.replies == []


def test_line_client_calls_messaging_api():
    calls = []

    def handler(request: httpx.Request):
        calls.append(request)
        if request.method == "GET":
            return httpx.Response(200, content=b"pdf-bytes")
        return httpx.Response(200, json={})

    client = LineClient("token", httpx.Client(transport=httpx.MockTransport(handler)))
    assert client.download_content("42") == b"pdf-bytes"
    client.reply_text("rt", "已收到")
    assert str(calls[0].url) == "https://api-data.line.me/v2/bot/message/42/content"
    assert calls[0].headers["Authorization"] == "Bearer token"
    assert str(calls[1].url) == "https://api.line.me/v2/bot/message/reply"
    assert json.loads(calls[1].content) == {"replyToken": "rt", "messages": [{"type": "text", "text": "已收到"}]}
