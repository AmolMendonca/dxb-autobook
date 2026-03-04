"""Airline URL map and natural-language task prompt builders for Browser Use."""

from __future__ import annotations

from .config import AIRLINE_URLS, GOOGLE_FLIGHTS_URL
from .models import FlightInfo, PassengerInfo, PaymentInfo


def get_airline_url(airline: str) -> str | None:
    """Look up the booking website URL for an airline.

    Tries exact match first, then case-insensitive substring match.
    Returns None if no match found.
    """
    # Exact match
    if airline in AIRLINE_URLS:
        return AIRLINE_URLS[airline]

    # Case-insensitive substring
    airline_lower = airline.lower()
    for name, url in AIRLINE_URLS.items():
        if name.lower() in airline_lower or airline_lower in name.lower():
            return url

    return None


def _format_passengers_for_prompt(
    passenger_counts: dict[str, int],
) -> str:
    """Format passenger counts as a readable string for prompts."""
    parts = []
    if passenger_counts["adults"]:
        parts.append(f"{passenger_counts['adults']} adult{'s' if passenger_counts['adults'] != 1 else ''}")
    if passenger_counts["children"]:
        parts.append(f"{passenger_counts['children']} child{'ren' if passenger_counts['children'] != 1 else ''}")
    if passenger_counts["infants"]:
        parts.append(f"{passenger_counts['infants']} infant{'s' if passenger_counts['infants'] != 1 else ''}")
    return ", ".join(parts)


def build_search_task(
    flight: FlightInfo,
    passenger_counts: dict[str, int],
    airline_url: str | None = None,
    use_google_flights: bool = False,
) -> str:
    """Build a natural-language task to search for a flight on an airline site."""
    pax = _format_passengers_for_prompt(passenger_counts)
    url = GOOGLE_FLIGHTS_URL if use_google_flights else (airline_url or GOOGLE_FLIGHTS_URL)
    site_name = "Google Flights" if use_google_flights or not airline_url else flight.airline

    return f"""\
Navigate to {url}

Search for a ONE-WAY flight with these details:
- From: Dubai (DXB)
- To: {flight.destination_city} ({flight.destination_airport_code})
- Date: {flight.date}
- Passengers: {pax}
- Cabin class: Any available (look for all cabin options if possible)

Steps:
1. Go to {url} and find the flight search form.
2. Enter the departure city as Dubai or DXB.
3. Enter the destination as {flight.destination_city} or {flight.destination_airport_code}.
4. Select ONE-WAY trip type.
5. Set the departure date to {flight.date}.
6. Set passengers to {pax}.
7. Click Search / Find Flights.
8. Wait for results to load.
9. Look for flight {flight.flight_number} or any flight departing around {flight.scheduled_time} to {flight.destination_city}.
10. Find the cheapest available option across all cabin classes.
11. Return the price, currency, cabin class, departure time, and arrival time.

If the site asks you to accept cookies or close popups, do so.
If you cannot find the specific flight, return found=false with an error_message explaining why."""


def build_booking_task(
    flight: FlightInfo,
    passengers: list[PassengerInfo],
) -> str:
    """Build a natural-language task to fill passenger details and proceed to payment."""
    passenger_details = []
    for i, p in enumerate(passengers, 1):
        details = f"  Passenger {i} ({p.passenger_type}): {p.first_name} {p.last_name}"
        if p.email:
            details += f", Email: {p.email}"
        if p.phone:
            details += f", Phone: {p.phone}"
        if p.passport_number:
            details += f", Passport: {p.passport_number}"
        if p.nationality:
            details += f", Nationality: {p.nationality}"
        if p.date_of_birth:
            details += f", DOB: {p.date_of_birth}"
        passenger_details.append(details)

    pax_text = "\n".join(passenger_details)

    return f"""\
You should already be on a flight booking page for:
- Flight: {flight.flight_number}
- Route: DXB → {flight.destination_city} ({flight.destination_airport_code})
- Date: {flight.date}

Select the cheapest available option if not already selected, then proceed to fill passenger details.

Passenger information:
{pax_text}

Steps:
1. If prompted to select a fare/cabin, pick the cheapest available option.
2. Click Continue / Proceed to passenger details.
3. Fill in ALL passenger information using the details above.
4. For any required fields not provided (title, gender, etc.), use reasonable defaults.
5. Fill in contact details using the first adult passenger's email and phone.
6. Click Continue / Proceed to payment.
7. STOP at the payment page. Do NOT enter any payment information yet.
8. Report back that you are on the payment page and ready for payment details.

IMPORTANT: Do NOT enter any payment/card details. Stop at the payment page."""


def build_payment_task(
    payment: PaymentInfo,
) -> str:
    """Build a natural-language task to enter payment details and confirm booking."""
    return f"""\
You should already be on the payment page for a flight booking.

Enter the following payment details:
- Card number: {payment.card_number}
- Expiry: {payment.expiry_month}/{payment.expiry_year}
- CVV/Security code: {payment.cvv}
- Cardholder name: {payment.cardholder_name}
{f'- Billing address: {payment.billing_address}' if payment.billing_address else ''}
{f'- Billing city: {payment.billing_city}' if payment.billing_city else ''}
{f'- Billing country: {payment.billing_country}' if payment.billing_country else ''}
{f'- Billing ZIP: {payment.billing_zip}' if payment.billing_zip else ''}

Steps:
1. Find the payment/card entry form on the page.
2. Enter the card number.
3. Enter the expiry date.
4. Enter the CVV/security code.
5. Enter the cardholder name.
6. If billing address fields are required, fill them in.
7. If there are terms and conditions checkboxes, check them.
8. Click Pay / Confirm / Complete Booking.
9. Wait for the confirmation page to load.
10. Extract the booking reference/PNR number and total price charged.

If payment fails, report the error message."""
