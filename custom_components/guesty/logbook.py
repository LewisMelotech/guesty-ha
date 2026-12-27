"""Describes Guesty action results in Home Assistant's Activity panel."""
from __future__ import annotations

from collections.abc import Callable

from homeassistant.components.logbook import LOGBOOK_ENTRY_MESSAGE, LOGBOOK_ENTRY_NAME
from homeassistant.core import Event, HomeAssistant, callback

from .const import DOMAIN, EVENT_ACTION_RESULT


@callback
def async_describe_events(
    hass: HomeAssistant,
    async_describe_event: Callable[[str, str, Callable[[Event], dict[str, str]]], None],
) -> None:
    """Register the description for guesty_action_result events."""

    @callback
    def _describe_action_result(event: Event) -> dict[str, str]:
        data = event.data
        message = data["action"].replace("_", " ").capitalize()
        message += " succeeded" if data["success"] else " failed"

        for key, label in (
            ("reservation_id", "reservation"),
            ("listing_id", "property"),
            ("task_id", "task"),
        ):
            if data.get(key):
                message += f" for {label} {data[key]}"
        if data.get("field"):
            message += f" ({data['field']})"

        if not data["success"]:
            if data.get("status_code") and data.get("response"):
                message += f" - Guesty answered {data['status_code']}: {data['response']}"
            else:
                message += f" - {data['error']}"

        return {LOGBOOK_ENTRY_NAME: "Guesty", LOGBOOK_ENTRY_MESSAGE: message}

    async_describe_event(DOMAIN, EVENT_ACTION_RESULT, _describe_action_result)
