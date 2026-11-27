"""Typed domain objects shared by the core, storage, and UI."""

from datetime import date, datetime, time
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class DeliveryStatus(str, Enum):
    BOOKED = "booked"
    PLANNED = "planned"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    FAILED = "failed"
    LOST = "lost"
    REVIEW = "review"


class ReviewState(str, Enum):
    OPEN = "open"
    APPROVED = "approved"
    REJECTED = "rejected"


class DomainModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Address(DomainModel):
    raw: str = Field(min_length=1)
    normalized: str = ""
    quality_score: float = Field(default=0.0, ge=0.0, le=1.0)
    flags: list[str] = Field(default_factory=list)


class AvailabilityWindow(DomainModel):
    day: date
    start: time
    end: time


class Delivery(DomainModel):
    id: str
    customer_name: str
    address: Address
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    service_date: date
    window: AvailabilityWindow | None = None
    status: DeliveryStatus = DeliveryStatus.BOOKED
    attempts: int = Field(default=0, ge=0)
    rider_id: str | None = None
    batch_id: str | None = None
    secondary_address: Address | None = None
    secondary_consent: bool = False
    secondary_confirmed_on: date | None = None
    secondary_attempted: bool = False
    created_at: datetime = Field(default_factory=datetime.now)


class Rider(DomainModel):
    id: str
    name: str
    capacity: int = Field(default=20, gt=0)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    available: bool = True


class DeliveryBatch(DomainModel):
    id: str
    rider_id: str
    service_date: date
    delivery_ids: list[str]


class RouteStop(DomainModel):
    delivery_id: str
    sequence: int = Field(gt=0)
    distance_from_previous_km: float = Field(ge=0)


class RiskAssessment(DomainModel):
    score: float = Field(ge=0.0, le=1.0)
    factors: dict[str, float]
    requires_review: bool


class FallbackOption(DomainModel):
    id: str
    label: str
    description: str
    available: bool = True


class DeliveryAttempt(DomainModel):
    delivery_id: str
    attempt_number: int = Field(gt=0)
    occurred_at: datetime = Field(default_factory=datetime.now)
    outcome: str
    evidence: list[str] = Field(default_factory=list)


class EvidenceFile(DomainModel):
    file_name: str = Field(min_length=1)
    content_type: str
    size_bytes: int = Field(gt=0)
    sha256: str = Field(min_length=64, max_length=64)
    stored_path: str


class ExceptionRecord(DomainModel):
    id: str
    delivery_id: str
    reason: str
    evidence: list[str] = Field(default_factory=list)
    evidence_files: list[EvidenceFile] = Field(default_factory=list)
    review_state: ReviewState = ReviewState.OPEN
    reviewer_note: str | None = None


class AuditEvent(DomainModel):
    id: str
    entity_type: str
    entity_id: str
    action: str
    details: dict[str, str | int | float | bool | None] = Field(default_factory=dict)
    occurred_at: datetime = Field(default_factory=datetime.now)
