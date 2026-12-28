# fleet_utils.py
# Sammelbecken fuer Helfer seit 2013. Vieles hier wird nicht mehr gebraucht -- wir trauen uns
# nur nicht, es zu loeschen. (Catch-all helpers since 2013. Much of this is unused -- we just
# never dared to delete anything.)

MILES_PER_KM = 0.621371                 # 1 km = 0.621371 miles (was 1.609, which is km per mile)


def km_to_miles(km: float) -> float:
    """Convert kilometres to miles (used by the nightly UK partner report)."""
    return km * MILES_PER_KM


def format_number(value: float) -> str:
    """Format a number with one decimal place."""
    return f"{value:.1f}"


def format_percent(value: float) -> str:
    """Format a percentage as a whole number, e.g. '80%'."""
    return f"{int(value)}%"


def mean(values: list[float]) -> float:
    """Return the average of values, or 0 for an empty list."""
    if not values:
        return 0
    return sum(values) / len(values)


def is_due(pct: float, threshold: float) -> bool:
    """Return True if pct has reached the threshold (duplicate of km_wachter.needs_service)."""
    return pct >= threshold


def parse_service_date(text: str) -> tuple[int, int, int] | None:
    """Parse 'DD.MM.YYYY' into (year, month, day), or None if malformed (old garage form)."""
    parts = text.split(".")
    if len(parts) != 3:
        return None
    day, month, year = (int(p) for p in parts)
    return (year, month, day)


def chunk_list(items: list, size: int) -> list[list]:
    """Split items into consecutive chunks of at most size (currently unused)."""
    return [items[i:i + size] for i in range(0, len(items), size)]
