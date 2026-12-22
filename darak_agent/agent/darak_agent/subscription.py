"""Until when the Home's Darak Subscription runs. Darak tells the hub, only so that the Homeowner can see it."""

import json
import re
from datetime import date

from .enrollment import write_private_json


def _path(client):
    return client.tech_path.with_name("subscription.json")


def valid(ends_on):
    """A day as Darak writes it, or None for no end."""
    if ends_on is None:
        return True
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", ends_on)) and date.fromisoformat(ends_on) is not None
    except (TypeError, ValueError):
        return False


async def subscription_set(client, params):
    write_private_json(_path(client), {"ends_on": params["ends_on"]})
    return {"ends_on": params["ends_on"]}


def read(client):
    """What Darak said last: {"ends_on": a date or None}, or None when it has said nothing."""
    try:
        ends_on = json.loads(_path(client).read_text())["ends_on"]
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        return None
    if not valid(ends_on):
        return None
    return {"ends_on": ends_on and date.fromisoformat(ends_on)}
