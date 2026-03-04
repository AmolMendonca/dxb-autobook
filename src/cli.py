"""Rich terminal UI for flight display and user input collection."""

from __future__ import annotations

import getpass

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from .models import FlightInfo, PassengerInfo, PaymentInfo

console = Console()


def collect_passengers() -> dict[str, int]:
    """Prompt for number of adults, children, and infants."""
    console.print(Panel("[bold]Passenger Information[/bold]", expand=False))

    adults = IntPrompt.ask("Number of adults (12+)", default=1)
    children = IntPrompt.ask("Number of children (2-11)", default=0)
    infants = IntPrompt.ask("Number of infants (under 2)", default=0)

    if adults < 1:
        console.print("[red]At least 1 adult is required.[/red]")
        adults = 1

    total = adults + children + infants
    console.print(
        f"\n[green]Total passengers: {total} "
        f"({adults} adult{'s' if adults != 1 else ''}, "
        f"{children} child{'ren' if children != 1 else ''}, "
        f"{infants} infant{'s' if infants != 1 else ''})[/green]\n"
    )

    return {"adults": adults, "children": children, "infants": infants}


def display_flights(flights: list[FlightInfo]) -> None:
    """Display flights in a Rich table."""
    table = Table(
        title="DXB Departures — Non-GCC Destinations (Next 48h)",
        show_lines=True,
    )

    table.add_column("#", style="bold cyan", width=4)
    table.add_column("Flight", style="bold")
    table.add_column("Airline")
    table.add_column("Destination")
    table.add_column("Code", style="dim")
    table.add_column("Date")
    table.add_column("Time", style="green")
    table.add_column("Status")
    table.add_column("Stops", style="dim")

    for i, flight in enumerate(flights, 1):
        status_style = ""
        status_lower = flight.status.lower()
        if "delay" in status_lower:
            status_style = "yellow"
        elif "cancel" in status_lower:
            status_style = "red"
        elif any(k in status_lower for k in ("on time", "scheduled", "estimated")):
            status_style = "green"

        table.add_row(
            str(i),
            flight.flight_number,
            flight.airline,
            flight.destination_city,
            flight.destination_airport_code,
            flight.date,
            flight.scheduled_time,
            f"[{status_style}]{flight.status}[/{status_style}]" if status_style else flight.status,
            flight.stops or "Nonstop",
        )

    console.print(table)


def select_flight(flights: list[FlightInfo]) -> FlightInfo:
    """Let user pick a flight by number."""
    while True:
        choice = IntPrompt.ask(
            f"\nSelect a flight [1-{len(flights)}]",
            default=1,
        )
        if 1 <= choice <= len(flights):
            selected = flights[choice - 1]
            console.print(
                f"\n[bold green]Selected:[/bold green] {selected.flight_number} "
                f"→ {selected.destination_city} ({selected.destination_airport_code}) "
                f"at {selected.scheduled_time} on {selected.date}\n"
            )
            return selected
        console.print(f"[red]Please enter a number between 1 and {len(flights)}.[/red]")


def collect_passenger_info(
    passenger_counts: dict[str, int],
) -> list[PassengerInfo]:
    """Collect details for each passenger interactively."""
    passengers: list[PassengerInfo] = []

    for ptype, count in [
        ("adult", passenger_counts["adults"]),
        ("child", passenger_counts["children"]),
        ("infant", passenger_counts["infants"]),
    ]:
        for i in range(count):
            label = f"{ptype.capitalize()} {i + 1}" if count > 1 else ptype.capitalize()
            console.print(Panel(f"[bold]{label} Details[/bold]", expand=False))

            first = Prompt.ask("First name")
            last = Prompt.ask("Last name")
            email = Prompt.ask("Email", default="") or None
            phone = Prompt.ask("Phone number", default="") or None
            passport = Prompt.ask("Passport number", default="") or None
            nationality = Prompt.ask("Nationality", default="") or None
            dob = Prompt.ask("Date of birth (YYYY-MM-DD)", default="") or None

            passengers.append(
                PassengerInfo(
                    passenger_type=ptype,
                    first_name=first,
                    last_name=last,
                    email=email,
                    phone=phone,
                    passport_number=passport,
                    nationality=nationality,
                    date_of_birth=dob,
                )
            )

    return passengers


def collect_payment_info() -> PaymentInfo:
    """Collect payment card details (CVV/card number hidden)."""
    console.print(Panel("[bold]Payment Details[/bold]", expand=False))

    card_number = getpass.getpass("Card number: ")
    expiry_month = Prompt.ask("Expiry month (MM)")
    expiry_year = Prompt.ask("Expiry year (YY or YYYY)")
    cvv = getpass.getpass("CVV: ")
    cardholder = Prompt.ask("Cardholder name")
    address = Prompt.ask("Billing address", default="") or None
    city = Prompt.ask("Billing city", default="") or None
    country = Prompt.ask("Billing country", default="") or None
    zip_code = Prompt.ask("Billing ZIP/postal code", default="") or None

    return PaymentInfo(
        card_number=card_number,
        expiry_month=expiry_month,
        expiry_year=expiry_year,
        cvv=cvv,
        cardholder_name=cardholder,
        billing_address=address,
        billing_city=city,
        billing_country=country,
        billing_zip=zip_code,
    )


def confirm_payment(
    flight: FlightInfo,
    price: float | None,
    currency: str | None,
) -> bool:
    """Show flight summary and price, ask for final confirmation."""
    price_str = f"{currency} {price:,.2f}" if price and currency else "Price not confirmed"

    console.print()
    console.print(
        Panel(
            f"[bold]Booking Summary[/bold]\n\n"
            f"Flight: {flight.flight_number} ({flight.airline})\n"
            f"Route:  DXB → {flight.destination_city} ({flight.destination_airport_code})\n"
            f"Date:   {flight.date} at {flight.scheduled_time}\n"
            f"Price:  [bold yellow]{price_str}[/bold yellow]",
            expand=False,
            border_style="green",
        )
    )

    return Confirm.ask("\n[bold red]Confirm payment and complete booking?[/bold red]")
