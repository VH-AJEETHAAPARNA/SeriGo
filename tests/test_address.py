from core.address import assess_address, normalize_address, score_address


def test_normalizes_whitespace_and_repeated_punctuation():
    assert normalize_address("  12  Oak St,,  City  ") == "12 Oak St, City"


def test_flags_incomplete_address():
    address = assess_address("Oak Street")
    assert "missing_street_number" in address.flags
    assert address.quality_score < 1


def test_empty_address_has_zero_score():
    assert score_address("  ") == 0
