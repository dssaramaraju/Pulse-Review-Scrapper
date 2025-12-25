from datetime import datetime


def parse_date(date_str: str):
    """
    Convert a date string (YYYY-MM-DD) into a date object.
    Raises ValueError if format is invalid.
    """
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(
            f"Invalid date format: {date_str}. Expected YYYY-MM-DD"
        )
