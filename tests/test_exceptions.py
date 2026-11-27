import pytest

from core.exceptions import decide_exception, validate_exception_evidence
from core.models import ExceptionRecord, ReviewState


def test_exception_requires_evidence():
    record = ExceptionRecord(id="EX-1", delivery_id="D-1", reason="No answer")
    with pytest.raises(ValueError, match="evidence"):
        validate_exception_evidence(record)


def test_review_decision_requires_note():
    record = ExceptionRecord(
        id="EX-1", delivery_id="D-1", reason="No answer", evidence=["door photo"]
    )
    with pytest.raises(ValueError, match="note"):
        decide_exception(record, ReviewState.APPROVED, " ")
