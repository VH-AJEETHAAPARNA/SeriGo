"""Evidence validation and review-state transitions."""

from core.models import ExceptionRecord, ReviewState


def validate_exception_evidence(record: ExceptionRecord) -> ExceptionRecord:
    if not record.reason.strip():
        raise ValueError("Exception reason is required")
    if not record.evidence_files:
        raise ValueError("At least one uploaded evidence document is required")
    if any(not item.strip() for item in record.evidence):
        raise ValueError("Evidence notes cannot be blank")
    return record


def decide_exception(
    record: ExceptionRecord,
    state: ReviewState,
    reviewer_note: str,
) -> ExceptionRecord:
    if state is ReviewState.OPEN:
        raise ValueError("A review decision must be approved or rejected")
    if not reviewer_note.strip():
        raise ValueError("A reviewer note is required")
    validate_exception_evidence(record)
    return record.model_copy(update={"review_state": state, "reviewer_note": reviewer_note.strip()})
