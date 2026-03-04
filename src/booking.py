"""3-phase booking orchestrator using Browser Use Cloud SDK."""

from __future__ import annotations

from browser_use_sdk import AsyncBrowserUse
from rich.console import Console

from .airline_strategies import (
    build_booking_task,
    build_payment_task,
    build_search_task,
    get_airline_url,
)
from .config import PROXY_US
from .models import (
    BookingConfirmation,
    BookingSearchResult,
    FlightInfo,
    PassengerInfo,
    PaymentInfo,
)

console = Console()


class BookingOrchestrator:
    """Manages the 3-phase booking flow: search -> passenger fill -> payment."""

    def __init__(self, client: AsyncBrowserUse):
        self.client = client
        self.session_id: str | None = None

    async def _ensure_session(self) -> str:
        """Create a booking session with US proxy if not already active."""
        if self.session_id is None:
            session = await self.client.sessions.create_session(
                proxy_country_code=PROXY_US
            )
            self.session_id = str(session.id)
            console.print(f"[dim]Booking session created: {self.session_id}[/dim]")
        return self.session_id

    async def cleanup(self) -> None:
        """Stop the booking session."""
        if self.session_id:
            try:
                await self.client.sessions.update_session(
                    session_id=self.session_id, action="stop"
                )
                console.print("[dim]Booking session stopped.[/dim]")
            except Exception:
                pass
            self.session_id = None

    async def _run_task(self, task_text: str, schema=None):
        """Run a Browser Use task and wait for completion."""
        session_id = await self._ensure_session()
        kwargs = {"task": task_text, "session_id": session_id}
        if schema is not None:
            kwargs["schema"] = schema

        task_handle = await self.client.tasks.create_task(**kwargs)
        return await task_handle.complete()

    async def search_flight(
        self,
        flight: FlightInfo,
        passenger_counts: dict[str, int],
    ) -> BookingSearchResult:
        """Phase 1: Search for the flight on the airline's website.

        Falls back to Google Flights if the airline site fails.
        """
        airline_url = get_airline_url(flight.airline)

        # Try airline website first
        if airline_url:
            console.print(
                f"[cyan]Searching {flight.airline} website for "
                f"{flight.flight_number}...[/cyan]"
            )
            task_text = build_search_task(flight, passenger_counts, airline_url)

            try:
                result = await self._run_task(task_text, schema=BookingSearchResult)

                if result.parsed_output and result.parsed_output.found:
                    out = result.parsed_output
                    console.print(
                        f"[green]Found! {out.currency} {out.price} "
                        f"({out.cabin_class})[/green]"
                    )
                    return out
                else:
                    msg = (
                        result.parsed_output.error_message
                        if result.parsed_output
                        else "Unknown error"
                    )
                    console.print(
                        f"[yellow]Airline site search failed: {msg}[/yellow]"
                    )
            except Exception as e:
                console.print(f"[yellow]Airline site error: {e}[/yellow]")

            # Stop failed session and create a new one for Google Flights fallback
            await self.cleanup()

        # Fallback to Google Flights
        console.print("[cyan]Falling back to Google Flights...[/cyan]")
        task_text = build_search_task(
            flight, passenger_counts, use_google_flights=True
        )

        result = await self._run_task(task_text, schema=BookingSearchResult)

        if result.parsed_output and result.parsed_output.found:
            out = result.parsed_output
            console.print(
                f"[green]Found on Google Flights! {out.currency} "
                f"{out.price} ({out.cabin_class})[/green]"
            )
            return out

        error = (
            result.parsed_output.error_message
            if result.parsed_output
            else "No results found"
        )
        console.print(f"[red]Google Flights search also failed: {error}[/red]")
        return BookingSearchResult(found=False, error_message=error)

    async def fill_passenger_details(
        self,
        flight: FlightInfo,
        passengers: list[PassengerInfo],
    ) -> bool:
        """Phase 2: Fill passenger details and stop at payment page.

        Returns True if successfully reached the payment page.
        """
        if not self.session_id:
            console.print("[red]No active session for passenger fill.[/red]")
            return False

        console.print("[cyan]Filling passenger details...[/cyan]")
        task_text = build_booking_task(flight, passengers)

        try:
            result = await self._run_task(task_text)
            console.print("[green]Passenger details filled. At payment page.[/green]")

            if result.output:
                console.print(f"[dim]Agent response: {result.output[:300]}[/dim]")
            return True

        except Exception as e:
            console.print(f"[red]Error filling passenger details: {e}[/red]")
            return False

    async def complete_payment(
        self,
        payment: PaymentInfo,
    ) -> BookingConfirmation:
        """Phase 3: Enter payment details and confirm booking.

        Returns booking confirmation with reference number.
        """
        if not self.session_id:
            console.print("[red]No active session for payment.[/red]")
            return BookingConfirmation(
                confirmed=False,
                error_message="No active booking session",
            )

        console.print("[cyan]Processing payment...[/cyan]")
        task_text = build_payment_task(payment)

        try:
            result = await self._run_task(task_text, schema=BookingConfirmation)

            if result.parsed_output and result.parsed_output.confirmed:
                console.print(
                    f"[bold green]Booking confirmed! "
                    f"Reference: {result.parsed_output.booking_reference}[/bold green]"
                )
                return result.parsed_output
            else:
                error = (
                    result.parsed_output.error_message
                    if result.parsed_output
                    else "Unknown error"
                )
                console.print(f"[red]Payment failed: {error}[/red]")
                return result.parsed_output or BookingConfirmation(
                    confirmed=False, error_message="No response from payment"
                )

        except Exception as e:
            console.print(f"[red]Payment error: {e}[/red]")
            return BookingConfirmation(
                confirmed=False, error_message=str(e)
            )
