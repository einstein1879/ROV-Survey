"""Pure calculation and input-validation functions."""

from datetime import datetime


def parse_time(time_text):
    """Convert HH:MM to minutes after midnight."""
    try:
        parsed = datetime.strptime(time_text.strip(), "%H:%M")
        return parsed.hour * 60 + parsed.minute
    except (ValueError, AttributeError):
        raise ValueError("Enter time in HH:MM format (e.g. 08:30).")


def calculate_duration(start_time, end_time):
    """Calculate elapsed minutes; supports an operation crossing midnight."""
    start_minutes = parse_time(start_time)
    end_minutes = parse_time(end_time)
    duration = (end_minutes - start_minutes) % (24 * 60)

    if duration == 0:
        raise ValueError("Start time and end time cannot be the same.")

    return duration


def format_duration(total_minutes):
    """Format minutes as a readable hours/minutes string."""
    hours = total_minutes // 60
    minutes = total_minutes % 60
    parts = []

    if hours:
        parts.append(f"{hours} {'hour' if hours == 1 else 'hours'}")

    if minutes:
        parts.append(f"{minutes} {'minute' if minutes == 1 else 'minutes'}")

    if len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    return parts[0] if parts else "0 minutes"


def percentage(part, whole):
    """Return a percentage safely when the denominator is zero."""
    return part / whole * 100 if whole > 0 else 0.0


def non_negative_float(value, field_name):
    try:
        number = float(value or 0)
    except (TypeError, ValueError):
        raise ValueError(f"Enter a valid number for {field_name}.")

    if number < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return number


def non_negative_int(value, field_name):
    try:
        number = int(value or 0)
    except (TypeError, ValueError):
        raise ValueError(f"Enter a valid whole number for {field_name}.")

    if number < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return number
