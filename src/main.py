"""Entry point — orchestrates the full DXB flight discovery and booking flow."""

from __future__ import annotations

import asyncio
import sys

from dotenv import load_dotenv
from browser_use_sdk import AsyncBrowserUse
from rich.console import Console
from rich.panel import Panel

from .booking import BookingOrchestrator
from .cli import (
    collect_passenger_info,
    collect_passengers,
    collect_payment_info,
    confirm_payment,
    display_flights,
    select_flight,
)
from .filters import filter_flights
from .scraper import scrape_dxb_departures

console = Console()


async def main() -> None:
    load_dotenv()

    console.print(
        Panel(
            "[bold cyan]DXB Flight Discovery & Booking[/bold cyan]\n"
            "Scrapes real-time DXB departures, filters non-GCC destinations,\n"
            "and books flights via airline websites using Browser Use Cloud.",
            expand=False,
            border_style="cyan",
        )
    )

    import os
    api_key = os.getenv("BROWSER_USE_API_KEY")
    if not api_key:
        console.print("[red]BROWSER_USE_API_KEY not set in .env[/red]")
        return
    client = AsyncBrowserUse(api_key=api_key)
    orchestrator = BookingOrchestrator(client)

    try:
        # --- Phase 1: Collect passenger counts ---
        passenger_counts = collect_passengers()

        # --- Phase 2: Scrape DXB departures ---
        console.print("\n[bold]Phase 1: Scraping DXB departures...[/bold]")
        raw_flights = await scrape_dxb_departures(client)

        if not raw_flights:
            console.print("[red]No flights found from DXB. Exiting.[/red]")
            return

        console.print(f"[green]Scraped {len(raw_flights)} total flights.[/green]")

        # --- Phase 3: Filter flights ---
        console.print("\n[bold]Phase 2: Filtering flights...[/bold]")
        flights = filter_flights(raw_flights)

        if not flights:
            console.print(
                "[red]No eligible flights after filtering "
                "(all GCC, cancelled, or outside time window). Exiting.[/red]"
            )
            return

        console.print(
            f"[green]{len(flights)} flights after filtering "
            f"(removed {len(raw_flights) - len(flights)} GCC/cancelled/out-of-window).[/green]"
        )

        # --- Phase 4: Display and select ---
        console.print("\n[bold]Phase 3: Available flights[/bold]")
        display_flights(flights)
        selected_flight = select_flight(flights)

        # --- Phase 5: Search airline website ---
        console.print("\n[bold]Phase 4: Searching for booking options...[/bold]")
        search_result = await orchestrator.search_flight(
            selected_flight, passenger_counts
        )

        if not search_result.found:
            console.print(
                "[red]Could not find this flight for booking. "
                "Try selecting a different flight.[/red]"
            )
            return

        # Show price and ask to proceed
        price_str = (
            f"{search_result.currency} {search_result.price:,.2f}"
            if search_result.price and search_result.currency
            else "Price shown on site"
        )
        console.print(
            f"\n[bold]Best price found:[/bold] [yellow]{price_str}[/yellow] "
            f"({search_result.cabin_class or 'N/A'})"
        )

        from rich.prompt import Confirm

        if not Confirm.ask("Proceed to booking?"):
            console.print("[yellow]Booking cancelled.[/yellow]")
            return

        # --- Phase 6: Collect passenger details and fill ---
        console.print("\n[bold]Phase 5: Passenger details[/bold]")
        passengers = collect_passenger_info(passenger_counts)

        console.print("\n[cyan]Filling passenger details on booking site...[/cyan]")
        pax_ok = await orchestrator.fill_passenger_details(
            selected_flight, passengers
        )

        if not pax_ok:
            console.print(
                "[red]Failed to fill passenger details. Booking aborted.[/red]"
            )
            return

        # --- Phase 7: Payment ---
        console.print("\n[bold]Phase 6: Payment[/bold]")
        if not confirm_payment(
            selected_flight, search_result.price, search_result.currency
        ):
            console.print("[yellow]Payment cancelled by user.[/yellow]")
            return

        payment = collect_payment_info()

        confirmation = await orchestrator.complete_payment(payment)

        # --- Result ---
        if confirmation.confirmed:
            body = f"[bold green]Booking Confirmed![/bold green]\n\nReference: {confirmation.booking_reference}"
            if confirmation.total_price and confirmation.currency:
                body += f"\nTotal: {confirmation.currency} {confirmation.total_price:,.2f}"
            console.print(Panel(body, border_style="green", expand=False))
        else:
            console.print(
                f"[red]Booking failed: {confirmation.error_message}[/red]"
            )

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user.[/yellow]")
    except Exception as e:
        console.print(f"[red]Unexpected error: {e}[/red]")
        raise
    finally:
        # Always clean up sessions to avoid cost leaks
        await orchestrator.cleanup()
        console.print("[dim]All sessions cleaned up.[/dim]")


def run() -> None:
    """Synchronous entry point."""
    asyncio.run(main())


if __name__ == "__main__":
    run()
