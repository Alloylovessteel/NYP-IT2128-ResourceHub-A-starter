"""Bounded validation and consistent local time handling."""
import re
import time
from datetime import datetime, timezone, timedelta

SGT = timezone(timedelta(hours=8))

class InvalidInput(ValueError):
    pass


def text_value(raw, *, label, maximum, required=True):
    value = (raw or "").strip()
    if (required and not value) or len(value) > maximum or "\x00" in value:
        raise InvalidInput(f"Invalid {label}.")
    return value


def identifier(raw):
    try:
        value = int(raw)
        if not 0 < value <= 2**31 - 1:
            raise ValueError
        return value
    except (TypeError, ValueError):
        raise InvalidInput("Invalid record identifier.") from None


def username(raw):
    value = text_value(raw, label="username", maximum=40).lower()
    if not re.fullmatch(r"[a-z0-9_.-]{3,40}", value):
        raise InvalidInput("Username must contain 3–40 letters, digits, dots, underscores or hyphens.")
    return value


def email(raw):
    value = text_value(raw, label="email", maximum=254)
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
        raise InvalidInput("Enter a valid email address.")
    return value


def password(raw):
    if not raw or not 12 <= len(raw) <= 128 or "\x00" in raw:
        raise InvalidInput("Password must contain 12–128 characters.")
    return raw


def choice(raw, allowed, label):
    if raw not in allowed:
        raise InvalidInput(f"Invalid {label}.")
    return raw


def future_timestamp(raw, now):
    try:
        value = int(datetime.strptime(raw, "%Y-%m-%dT%H:%M").replace(tzinfo=SGT).timestamp())
        if value <= now:
            raise ValueError
        return value
    except (TypeError, ValueError, OverflowError):
        raise InvalidInput("Enter a future date and time (Singapore time).") from None


def format_timestamp(value):
    if value is None:
        return "—"
    return datetime.fromtimestamp(value, tz=SGT).strftime("%d %b %Y %H:%M SGT")


def current_time(clock=None):
    return int(clock() if clock else time.time())
