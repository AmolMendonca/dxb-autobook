"""Pydantic schemas for structured Browser Use output and user data."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


# --- Browser Use output schemas ---


class FlightInfo(BaseModel):
    """A single departure flight from DXB."""

    flight_number: str = Field(description="IATA flight number, e.g. EK203")
    airline: str = Field(description="Airline name, e.g. Emirates")
    destination_city: str = Field(description="Destination city name")
    destination_airport_code: str = Field(
        description="Destination IATA airport code, e.g. LHR"
    )
    scheduled_time: str = Field(
        description="Scheduled departure time in HH:MM format (24h)"
    )
    status: str = Field(
        description="Flight status: Scheduled, Estimated, On Time, Delayed, Cancelled, Departed, etc."
    )
    date: str = Field(description="Departure date in YYYY-MM-DD format")
    stops: Optional[str] = Field(
        default=None,
        description="Stop/via cities if any, e.g. 'via Bahrain' or 'Nonstop'",
    )


class FlightList(BaseModel):
    """Structured output from DXB departures scrape."""

    flights: list[FlightInfo] = Field(description="List of departure flights")
    has_more_flights: bool = Field(
        default=False,
        description="True if there are more flights to load (pagination)",
    )


class BookingSearchResult(BaseModel):
    """Result of searching for a flight on an airline website."""

    found: bool = Field(description="Whether a matching flight was found")
    price: Optional[float] = Field(default=None, description="Ticket price")
    currency: Optional[str] = Field(default=None, description="Price currency, e.g. USD")
    cabin_class: Optional[str] = Field(
        default=None, description="Cabin class: Economy, Business, First"
    )
    departure_time: Optional[str] = Field(
        default=None, description="Departure time shown on booking site"
    )
    arrival_time: Optional[str] = Field(
        default=None, description="Arrival time shown on booking site"
    )
    error_message: Optional[str] = Field(
        default=None, description="Error message if search failed"
    )


class BookingConfirmation(BaseModel):
    """Result of completing a booking."""

    confirmed: bool = Field(description="Whether booking was confirmed successfully")
    booking_reference: Optional[str] = Field(
        default=None, description="Booking/PNR reference code"
    )
    total_price: Optional[float] = Field(default=None, description="Total price charged")
    currency: Optional[str] = Field(default=None, description="Currency of total price")
    error_message: Optional[str] = Field(
        default=None, description="Error message if booking failed"
    )


# --- User input models ---


class PassengerInfo(BaseModel):
    """Passenger details for booking."""

    passenger_type: str = Field(description="adult, child, or infant")
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    passport_number: Optional[str] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[str] = Field(
        default=None, description="Date of birth in YYYY-MM-DD format"
    )


class PaymentInfo(BaseModel):
    """Payment card details."""

    card_number: str
    expiry_month: str
    expiry_year: str
    cvv: str
    cardholder_name: str
    billing_address: Optional[str] = None
    billing_city: Optional[str] = None
    billing_country: Optional[str] = None
    billing_zip: Optional[str] = None
