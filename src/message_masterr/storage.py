import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TAIPEI = ZoneInfo("Asia/Taipei")

CATEGORIES = {
    "pdf": {".pdf"},
    "excel": {".xls", ".xlsx", ".xlsm", ".csv", ".ods"},
    "word": {".doc", ".docx", ".odt", ".rtf"},
    "image": {".jpg", ".jpeg", ".png", ".gif", ".heic", ".webp", ".tif", ".tiff", ".bmp"},
    "archive": {".zip", ".rar", ".7z"},
}

_UNSAFE = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def categorize(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    for category, suffixes in CATEGORIES.items():
        if suffix in suffixes:
            return category
    return "other"


def safe_filename(filename: str) -> str:
    """只取檔名本身並移除 Windows/Unix 不允許的字元，保留中文。"""
    name = re.split(r"[\\/]", filename)[-1]
    name = _UNSAFE.sub("_", name).strip(" .")
    return name or "unnamed"


def save_file(storage_dir: Path, message_id: str, filename: str, content: bytes, timestamp_ms: int) -> Path:
    """存成 <storage_dir>/<台北日期>/<類別>/<message_id>_<檔名>，回傳存檔路徑。"""
    day = datetime.fromtimestamp(timestamp_ms / 1000, TAIPEI).strftime("%Y-%m-%d")
    target_dir = storage_dir / day / categorize(filename)
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / f"{message_id}_{safe_filename(filename)}"
    path.write_bytes(content)
    return path
