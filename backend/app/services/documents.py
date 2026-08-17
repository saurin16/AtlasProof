import re
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader

from app.core.config import get_settings

ALLOWED = {
    ".pdf": {"application/pdf", "application/octet-stream"},
    ".txt": {"text/plain", "application/octet-stream"},
    ".md": {"text/markdown", "text/plain", "application/octet-stream"},
    ".png": {"image/png"},
    ".jpg": {"image/jpeg"},
    ".jpeg": {"image/jpeg"},
}


def safe_filename(name: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9._-]", "_", Path(name).name)
    return clean[:200] or "document"


async def save_upload(upload: UploadFile, case_id: str) -> tuple[str, str, str]:
    settings = get_settings()
    filename = safe_filename(upload.filename or "document")
    ext = Path(filename).suffix.lower()
    content_type = (upload.content_type or "application/octet-stream").lower()
    if ext not in ALLOWED or content_type not in ALLOWED[ext]:
        raise HTTPException(415, "Unsupported file. Upload PDF, TXT, Markdown, PNG, or JPEG.")
    content = await upload.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File exceeds the {settings.max_upload_mb} MB limit.")
    if not content:
        raise HTTPException(400, "The uploaded file is empty.")
    case_dir = settings.upload_dir / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    storage_name = f"{uuid.uuid4()}{ext}"
    path = case_dir / storage_name
    path.write_bytes(content)
    try:
        text = extract_text(path, ext)
    except Exception as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(422, "The file could not be safely read.") from exc
    return filename, storage_name, text


def extract_text(path: Path, ext: str) -> str:
    if ext == ".pdf":
        text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    elif ext in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        text = "Image document uploaded; OCR requires the configured live provider."
    return re.sub(r"\s+", " ", text).strip()[:100_000]

