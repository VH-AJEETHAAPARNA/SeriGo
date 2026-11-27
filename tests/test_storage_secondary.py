from datetime import date

from core.address import assess_address
from core.models import EvidenceFile, ExceptionRecord
from storage.db import connect, initialize
from storage.repositories import list_deliveries, list_exceptions, save_delivery, save_exception


def test_secondary_fields_round_trip(tmp_path, delivery_factory):
    database = connect(tmp_path / "serigo.db")
    initialize(database)
    original = delivery_factory("D-1").model_copy(
        update={
            "secondary_address": assess_address("9 Lake View, Springfield, ST"),
            "secondary_consent": True,
            "secondary_confirmed_on": date(2026, 11, 25),
            "secondary_attempted": True,
        }
    )

    save_delivery(database, original)

    assert list_deliveries(database) == [original]
    database.close()


def test_exception_with_evidence_file_round_trip(tmp_path, delivery_factory):
    database = connect(tmp_path / "serigo.db")
    initialize(database)
    save_delivery(database, delivery_factory("D-1"))
    evidence = EvidenceFile(
        file_name="report.pdf",
        content_type="application/pdf",
        size_bytes=10,
        sha256="a" * 64,
        stored_path="data/generated/evidence/EX-1/report.pdf",
    )
    record = ExceptionRecord(
        id="EX-1", delivery_id="D-1", reason="Hospital visit", evidence_files=[evidence]
    )

    save_exception(database, record)

    assert list_exceptions(database) == [record]
    database.close()
