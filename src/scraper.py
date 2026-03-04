"""DXB flight scraping via Browser Use Cloud SDK."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from browser_use_sdk import AsyncBrowserUse
from rich.console import Console

from .config import DXB_FLIGHTS_URL, PROXY_UAE
from .models import FlightList

console = Console()


def _build_scrape_task(date_str: str) -> str:
    """Build the natural-language scrape task for a given date."""
    return f"""\
Navigate to {DXB_FLIGHTS_URL}

1. Click on the "Departures" tab if not already selected.
2. If there is a date selector or filter, select the date {date_str}.
3. Extract ONLY flights that meet ALL of these criteria:
   - Status is Scheduled, Estimated, On Time, or Delayed (SKIP Departed, Cancelled, Landed)
   - Airline is NOT Emirates (SKIP any Emirates flights entirely)
   For each qualifying flight collect:
   - flight_number (e.g. FZ1469)
   - airline name
   - destination_city
   - destination_airport_code (IATA 3-letter code)
   - scheduled_time in HH:MM 24-hour format
   - status (Scheduled, Estimated, On Time, or Delayed)
   - date in YYYY-MM-DD format (use {date_str})
   - stops (any intermediate stops or via cities mentioned, or null if nonstop/not shown)
4. If there is a "Show More", "Load More", "Show next flights", or similar button, click it to load more flights. But click it at most 3 times — after 3 clicks, stop loading more even if the button is still there (the site can bug out).
5. Set has_more_flights to false (we are intentionally capping pagination).
6. Return all qualifying flights as structured data."""


async def scrape_dxb_departures(client: AsyncBrowserUse) -> list:
    """Scrape DXB departures for today and tomorrow (48-hour window).

    Creates a Browser Use session with UAE proxy, scrapes flights,
    then stops the session.

    Returns a list of FlightInfo objects.
    """
    all_flights: list = []
    session = None

    try:
        # Create session with UAE proxy for DXB scraping
        session = await client.sessions.create_session(proxy_country_code=PROXY_UAE)
        session_id = str(session.id)
        console.print(f"[dim]Scraper session created: {session_id}[/dim]")

        # Only scrape March 5th
        date_str = "2026-03-05"
        console.print(f"[cyan]Scraping DXB departures for {date_str}...[/cyan]")

        task_text = _build_scrape_task(date_str)

        # create_task returns a wrapper; .complete() polls until finished
        task_handle = await client.tasks.create_task(
            task=task_text,
            session_id=session_id,
            schema=FlightList,
        )
        result = await task_handle.complete()

        if result.parsed_output and hasattr(result.parsed_output, "flights"):
            flights = result.parsed_output.flights
            console.print(
                f"[green]Found {len(flights)} flights for {date_str}[/green]"
            )
            all_flights.extend(flights)
        else:
            console.print(
                f"[yellow]No structured output for {date_str}[/yellow]"
            )
            if result.output:
                console.print(f"[dim]Raw output: {result.output[:200]}[/dim]")

    finally:
        if session:
            try:
                await client.sessions.update_session(
                    session_id=str(session.id), action="stop"
                )
                console.print("[dim]Scraper session stopped.[/dim]")
            except Exception:
                pass

    return all_flights
