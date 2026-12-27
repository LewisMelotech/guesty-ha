"""Records what Guesty answered to an action, so failures can be traced later.

Each outcome is fired as a guesty_action_result event. Home Assistant's
recorder stores it, logbook.py shows it in the Activity panel, and
automations can trigger on it.
"""
from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import Context, HomeAssistant, callback

from .api import GuestyApiError, truncate
from .const import EVENT_ACTION_RESULT


@callback
def async_record_action(
    hass: HomeAssistant,
    device_id: str | None,
    action: str,
    details: Mapping[str, Any],
    context: Context | None,
    *,
    response: Any = None,
    error: Exception | None = None,
) -> None:
    """Fire a guesty_action_result event for one finished action.

    `details` identifies what the action was asked to do. `device_id` puts
    the entry in that device's own Activity list, and the caller's `context`
    lets Home Assistant show which automation ran the action.
    """
    status = None
    if error is not None:
        # The handlers wrap the API error in a HomeAssistantError.
        api_error = error if isinstance(error, GuestyApiError) else error.__cause__
        if isinstance(api_error, GuestyApiError):
            status = api_error.status
            response = api_error.response
    elif response is not None:
        response = truncate(json.dumps(response, ensure_ascii=False))

    hass.bus.async_fire(
        EVENT_ACTION_RESULT,
        {
            **details,
            ATTR_DEVICE_ID: device_id,
            "action": action,
            "success": error is None,
            "error": (str(error) or type(error).__name__) if error is not None else None,
            "status_code": status,
            "response": response,
        },
        context=context,
    )
