"""Validation and storage for uploaded exception evidence documents."""

import hashlib
import re
from pathlib import Path

from core.models import EvidenceFile

MAX_EVIDENCE_BYTES = 5 * 1024 * 1024

# Extension -> (content type, required file signature at the start of the file).
_ALLOWED: dict[str, tuple[str, bytes]] = {
    ".pdf": ("application/pdf", b"%PDF-"),
    ".jpg": ("image/jpeg", b"\xff\xd8\xff"),
    ".jpeg": ("image/jpeg", b"\xff\xd8\xff"),
    ".png": ("image/png", b"\x89PNG\r\n\x1a\n"),
}


def _safe_part(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", value)


def validate_evidence_upload(file_name: str, data: bytes) -> tuple[str, str]:
    """Return (content_type, sha256) for a valid upload, or raise ValueError."""
    suffix = Path(file_name).suffix.lower()
    if suffix not in _ALLOWED:
        raise ValueError("Evidence must be a PDF, JPG, or PNG file")
    if not data:
        raise ValueError("Evidence file is empty")
    if len(data) > MAX_EVIDENCE_BYTES:
        raise ValueError("Evidence file must be 5 MB or smaller")
    content_type, signature = _ALLOWED[suffix]
    if not data.startswith(signature):
        raise ValueError("File content does not match its extension")
    return content_type, hashlib.sha256(data).hexdigest()


def store_evidence(root: Path, exception_id: str, file_name: str, data: bytes) -> EvidenceFile:
    """Validate an upload, write it under the exception's folder, and describe it."""
    content_type, digest = validate_evidence_upload(file_name, data)
    safe_name = _safe_part(Path(file_name).name)
    target_dir = root / _safe_part(exception_id)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{digest[:12]}_{safe_name}"
    target.write_bytes(data)
    return EvidenceFile(
        file_name=safe_name,
        content_type=content_type,
        size_bytes=len(data),
        sha256=digest,
        stored_path=str(target),
    )
