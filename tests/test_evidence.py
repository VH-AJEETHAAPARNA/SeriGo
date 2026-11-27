from pathlib import Path

import pytest

from core.evidence import MAX_EVIDENCE_BYTES, store_evidence, validate_evidence_upload

PDF = b"%PDF-1.4\n" + b"0" * 32
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
JPG = b"\xff\xd8\xff" + b"0" * 32


@pytest.mark.parametrize(
    ("file_name", "data", "content_type"),
    [
        ("scan.pdf", PDF, "application/pdf"),
        ("photo.png", PNG, "image/png"),
        ("PHOTO.JPG", JPG, "image/jpeg"),
    ],
)
def test_accepts_valid_documents(file_name, data, content_type):
    assert validate_evidence_upload(file_name, data)[0] == content_type


def test_rejects_unsupported_extension():
    with pytest.raises(ValueError, match="PDF, JPG, or PNG"):
        validate_evidence_upload("notes.txt", b"hello")


def test_rejects_empty_file():
    with pytest.raises(ValueError, match="empty"):
        validate_evidence_upload("scan.pdf", b"")


def test_rejects_content_that_does_not_match_extension():
    with pytest.raises(ValueError, match="does not match"):
        validate_evidence_upload("fake.pdf", b"just text, not a pdf")


def test_rejects_oversized_file():
    with pytest.raises(ValueError, match="5 MB"):
        validate_evidence_upload("big.pdf", b"%PDF-" + b"0" * MAX_EVIDENCE_BYTES)


def test_store_writes_file_and_describes_it(tmp_path):
    stored = store_evidence(tmp_path, "EX-1", "../scan report.pdf", PDF)

    assert Path(stored.stored_path).read_bytes() == PDF
    assert stored.size_bytes == len(PDF)
    assert stored.file_name == "scan_report.pdf"
    assert len(stored.sha256) == 64
