from datetime import date
from types import SimpleNamespace

import pytest

from app.services.clash_service import find_clashes, has_clash


def booking(start, end, status="Confirmed"):
    return SimpleNamespace(start_date=start, end_date=end, status=status)


# Existing booking: 10 Jan to 15 Jan (confirmed)
EXISTING = [booking(date(2026, 1, 10), date(2026, 1, 15))]


def test_partial_overlap_at_start():
    assert has_clash(date(2026, 1, 8), date(2026, 1, 12), EXISTING)


def test_partial_overlap_at_end():
    assert has_clash(date(2026, 1, 13), date(2026, 1, 20), EXISTING)


def test_new_booking_inside_existing():
    assert has_clash(date(2026, 1, 11), date(2026, 1, 13), EXISTING)


def test_new_booking_contains_existing():
    assert has_clash(date(2026, 1, 5), date(2026, 1, 20), EXISTING)


def test_same_single_day_as_end_day():
    assert has_clash(date(2026, 1, 15), date(2026, 1, 15), EXISTING)


def test_same_single_day_as_start_day():
    assert has_clash(date(2026, 1, 10), date(2026, 1, 10), EXISTING)


def test_exactly_same_dates():
    assert has_clash(date(2026, 1, 10), date(2026, 1, 15), EXISTING)


def test_starts_day_after_existing_ends_no_clash():
    assert not has_clash(date(2026, 1, 16), date(2026, 1, 18), EXISTING)


def test_ends_day_before_existing_starts_no_clash():
    assert not has_clash(date(2026, 1, 1), date(2026, 1, 9), EXISTING)


def test_accepted_booking_also_blocks():
    existing = [booking(date(2026, 1, 10), date(2026, 1, 15), "Accepted")]
    assert has_clash(date(2026, 1, 12), date(2026, 1, 13), existing)


@pytest.mark.parametrize("status", ["Requested", "Declined", "Cancelled"])
def test_non_blocking_statuses_do_not_clash(status):
    existing = [booking(date(2026, 1, 10), date(2026, 1, 15), status)]
    assert not has_clash(date(2026, 1, 12), date(2026, 1, 13), existing)


def test_no_existing_bookings():
    assert not has_clash(date(2026, 1, 1), date(2026, 1, 2), [])


def test_returns_only_the_clashing_ones():
    existing = [
        booking(date(2026, 1, 10), date(2026, 1, 15)),
        booking(date(2026, 2, 1), date(2026, 2, 5)),
    ]
    result = find_clashes(date(2026, 1, 12), date(2026, 1, 13), existing)
    assert len(result) == 1


def test_start_after_end_raises_error():
    with pytest.raises(ValueError):
        find_clashes(date(2026, 1, 20), date(2026, 1, 10), EXISTING)