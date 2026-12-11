import httpx

API_BASE = "https://api.line.me"
DATA_API_BASE = "https://api-data.line.me"


class LineClient:
    """LINE Messaging API 中本功能用到的兩個呼叫：下載訊息內容、回覆文字。"""

    def __init__(self, access_token: str, http: httpx.Client | None = None):
        self._http = http or httpx.Client(timeout=30)
        self._headers = {"Authorization": f"Bearer {access_token}"}

    def download_content(self, message_id: str) -> bytes:
        resp = self._http.get(f"{DATA_API_BASE}/v2/bot/message/{message_id}/content", headers=self._headers)
        resp.raise_for_status()
        return resp.content

    def reply_text(self, reply_token: str, text: str) -> None:
        resp = self._http.post(
            f"{API_BASE}/v2/bot/message/reply",
            headers=self._headers,
            json={"replyToken": reply_token, "messages": [{"type": "text", "text": text}]},
        )
        resp.raise_for_status()
