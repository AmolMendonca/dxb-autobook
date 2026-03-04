"""Pure Python filtering for DXB departure flights."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .config import (
    DEPARTURE_WINDOW_HOURS,
    GCC_AIRPORT_CODES,
    GCC_CITY_NAMES,
)
from .models import FlightInfo


def _is_bookable_status(status: str) -> bool:
    """Keep only flights that haven't left yet. Drop departed, cancelled, etc."""
    s = status.lower().strip()
    # Whitelist approach — only keep statuses that mean the flight is still bookable
    bookable = {"scheduled", "estimated", "on time", "on-time", "delayed", "boarding", "gate open", "gate closed", "final call"}
    return any(kw in s for kw in bookable)


def _is_gcc_destination(flight: FlightInfo) -> bool:
    """Check if destination is a GCC country by IATA code or city name."""
    code = flight.destination_airport_code.upper().strip()
    if code in GCC_AIRPORT_CODES:
        return True

    city = flight.destination_city.lower().strip()
    return city in GCC_CITY_NAMES


def _has_gcc_stop(flight: FlightInfo) -> bool:
    """Check if any stops/via cities are in GCC countries."""
    if not flight.stops:
        return False

    stops_lower = flight.stops.lower()
    if stops_lower in ("nonstop", "non-stop", "direct", "non stop"):
        return False

    # Check if any GCC city name appears in the stops string
    for city in GCC_CITY_NAMES:
        if city in stops_lower:
            return True

    # Check if any GCC airport code appears in the stops string
    stops_upper = flight.stops.upper()
    for code in GCC_AIRPORT_CODES:
        if code in stops_upper:
            return True

    return False


def _is_within_time_window(flight: FlightInfo) -> bool:
    """Check if flight departs within the configured time window."""
    try:
        flight_dt = datetime.strptime(
            f"{flight.date} {flight.scheduled_time}", "%Y-%m-%d %H:%M"
        )
    except ValueError:
        # If we can't parse the time, include the flight (don't filter out)
        return True

    # Use Dubai time (UTC+4) since all flight times are in Gulf Standard Time
    dubai_tz = timezone(timedelta(hours=4))
    now = datetime.now(dubai_tz).replace(tzinfo=None)
    window_end = now + timedelta(hours=DEPARTURE_WINDOW_HOURS)

    return now <= flight_dt <= window_end


def filter_flights(flights: list[FlightInfo]) -> list[FlightInfo]:
    """Apply all filters and return eligible flights.

    Filters:
    1. Active status (not cancelled)
    2. Non-GCC destination (by IATA code and city name)
    3. No GCC stops
    4. Within 48-hour departure window
    5. Deduplicate by (flight_number, date)
    """
    seen: set[tuple[str, str]] = set()
    filtered: list[FlightInfo] = []

    for flight in flights:
        # Status filter — only keep bookable flights
        if not _is_bookable_status(flight.status):
            continue

        # Exclude Emirates (all flights cancelled)
        if "emirates" in flight.airline.lower():
            continue

        # GCC destination filter
        if _is_gcc_destination(flight):
            continue

        # GCC stops filter
        if _has_gcc_stop(flight):
            continue

        # Time window filter
        if not _is_within_time_window(flight):
            continue

        # Dedup by (flight_number, date)
        key = (flight.flight_number.upper().strip(), flight.date)
        if key in seen:
            continue
        seen.add(key)

        filtered.append(flight)

    # Sort by scheduled departure time
    filtered.sort(key=lambda f: (f.date, f.scheduled_time))

    return filtered
