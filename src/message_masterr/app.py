import logging
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request

from .line_api import LineClient
from .signature import verify_signature
from .storage import categorize, safe_filename, save_file

logger = logging.getLogger(__name__)

CATEGORY_LABELS = {
    "pdf": "PDF",
    "excel": "Excel 試算表",
    "word": "Word 文件",
    "image": "圖片",
    "archive": "壓縮檔",
    "other": "其他檔案",
}


def _filename_for(message: dict) -> str | None:
    """回傳應存檔的檔名；不是要收的檔案類訊息則回傳 None。"""
    if message["type"] == "file":
        return message["fileName"]
    if message["type"] == "image" and message.get("contentProvider", {}).get("type", "line") == "line":
        return "照片.jpg"
    return None


def create_app(channel_secret: str, line: LineClient, storage_dir: Path) -> FastAPI:
    app = FastAPI(title="Message-Masterr LINE 收檔入口")

    @app.post("/callback")
    async def callback(request: Request):
        body = await request.body()
        signature = request.headers.get("X-Line-Signature", "")
        if not verify_signature(channel_secret, body, signature):
            raise HTTPException(status_code=400, detail="invalid signature")

        for event in (await request.json()).get("events", []):
            if event.get("type") != "message":
                continue
            message = event["message"]
            filename = _filename_for(message)
            if filename is None:
                continue
            content = line.download_content(message["id"])
            path = save_file(storage_dir, message["id"], filename, content, event["timestamp"])
            logger.info("saved %s", path)
            if event.get("replyToken"):
                line.reply_text(
                    event["replyToken"],
                    f"已收到{CATEGORY_LABELS[categorize(filename)]}：{safe_filename(filename)}",
                )
        return {"status": "ok"}

    return app


def create_app_from_env() -> FastAPI:
    """供 `uvicorn message_masterr.app:create_app_from_env --factory` 使用。"""
    return create_app(
        channel_secret=os.environ["LINE_CHANNEL_SECRET"],
        line=LineClient(os.environ["LINE_CHANNEL_ACCESS_TOKEN"]),
        storage_dir=Path(os.environ.get("STORAGE_DIR", "inbox")),
    )
