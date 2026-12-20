from datetime import date

# Only these statuses block a date (from the project plan)
BLOCKING_STATUSES = {"Accepted", "Confirmed"}


def dates_overlap(start_a: date, end_a: date, start_b: date, end_b: date) -> bool:
    """True if two whole-date ranges share at least one day.
    Both start and end days are included (so same-day counts)."""
    return start_a <= end_b and end_a >= start_b


def find_clashes(new_start: date, new_end: date, existing_bookings: list) -> list:
    """Return the existing bookings that clash with the new dates.

    Each existing booking must have: start_date, end_date, status.
    """
    if new_start > new_end:
        raise ValueError("start date cannot be after end date")

    clashes = []
    for booking in existing_bookings:
        if booking.status not in BLOCKING_STATUSES:
            continue
        if dates_overlap(new_start, new_end, booking.start_date, booking.end_date):
            clashes.append(booking)
    return clashes


def has_clash(new_start: date, new_end: date, existing_bookings: list) -> bool:
    return len(find_clashes(new_start, new_end, existing_bookings)) > 0