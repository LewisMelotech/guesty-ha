# Guesty for Home Assistant

<p align="center"><img src="assets/logo.svg" alt="Guesty for Home Assistant logo" width="160"></p>

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub release](https://img.shields.io/github/v/release/LewisMelotech/guesty-ha)](https://github.com/LewisMelotech/guesty-ha/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Home Assistant custom integration for [Guesty](https://www.guesty.com/), a property-management platform for short-term rentals. Each Guesty listing becomes a device, with live reservation, cleaning-status, task, and turnaround data as sensors underneath it - updated both on a poll interval and instantly via Guesty webhooks.

## Features

- One device per Guesty property, plus a nested "Reservation Info" device for stay-specific sensors
- Check-in, check-out, guest name, guest count, nights, and returning-guest status for the current or next reservation
- Cleaning status, turnaround time (gap between checkout and the next check-in), and last checkout time
- Custom fields - both listing- and reservation-level - are auto-discovered from your Guesty account, not hardcoded
- Live updates via a Guesty webhook (`reservation.new`), auto-registered and kept in sync by the integration - no manual webhook setup in Guesty's dashboard
- Guesty Tasks support: a per-property `todo` list, plus "Open tasks" and "Tasks due today" count sensors, with two-way sync for marking tasks complete
- An account-wide "Guesty Integration" device with portfolio-level sensors: check-ins today, check-outs today, same-day turnarounds, and task totals across every property
- A `guesty_reservation_new` event, plus native Home Assistant **device triggers** ("New reservation") selectable directly in the Automation UI - either scoped to one property or account-wide
- Services to fetch a reservation's current data on demand, list a property's future reservations, and write values back to Guesty custom fields
- Guesty's own response to every write, and the reason for every failed action, kept in Home Assistant's **Activity** so failures can be traced afterwards
- Configurable polling interval (default 15 minutes)

## Requirements

- A Guesty account with [Open API](https://open-api-docs.guesty.com/) access (a client ID and client secret)
- Home Assistant 2024.4.0 or newer

## Installation

### HACS (recommended)

1. In Home Assistant, go to **HACS → Integrations → ⋮ → Custom repositories**
2. Add `https://github.com/LewisMelotech/guesty-ha` with category **Integration**
3. Find and install **Guesty**, then restart Home Assistant

### Manual

Copy `custom_components/guesty` into your Home Assistant config's `custom_components/` folder, then restart.

## Configuration

Go to **Settings → Devices & services → Add Integration → Guesty** and enter:

- **Client ID** / **Client Secret** - from your Guesty Open API application
- **Webhook base URL** *(optional)* - only needed if Home Assistant sits behind a reverse proxy it doesn't already know its own external URL through
- **Polling interval** *(optional, default 15 minutes)* - how often reservations and tasks are re-fetched; both editable later via the integration's **Configure** option

The integration automatically creates (and keeps up to date) a Guesty-side webhook subscription so `reservation.new` events reach Home Assistant instantly, without waiting for the next poll.

## Entities

**Property device** (e.g. "Daisy")
- ID (the property's Guesty listing ID)
- Cleaning status
- Turnaround
- Last check-out
- Open tasks / Tasks due today (count sensors)
- Todo list (that property's task backlog)
- Listing-level custom fields
- Photo (the listing's cover photo, if Guesty's payload includes one)

**"`<Property>`: Reservation Info" device**
- ID (the current/next reservation's Guesty reservation ID)
- Check-in / Check-out
- Guest name, Number of guests, Nights, Returning guest
- Reservation-level custom fields

**"Guesty Integration" device** (account-wide, not tied to one property)
- Check-ins today
- Check-outs today
- Same-day turnarounds
- Total open tasks
- Tasks due today

## Automations

### Event

`guesty_reservation_new` fires on the Home Assistant event bus for every new confirmed reservation, across all properties, with event data:

```
listing_id, listing_name, reservation_id, confirmation_code, status,
guest_id, check_in, check_out, source,
reservation_custom_fields, listing_custom_fields
```

### Device triggers

"New reservation" is available directly in the Automation UI's **Add Trigger → Device** picker - no need to type the event type manually:

- On a property (or its Reservation Info device): fires only for that property's new reservations
- On the **Guesty Integration** device: fires for any property

## Services

| Service | Description |
|---|---|
| `guesty.set_reservation_custom_field` | Write a value to a custom field on a Guesty reservation |
| `guesty.get_reservation` | Fetch a reservation's current, authoritative data on demand |
| `guesty.get_future_reservations` | List a property's future confirmed reservations (e.g. for bulk-reprocessing after a lock or field change) |

`guesty.set_reservation_custom_field` can also return Guesty's response to the calling automation or script, via `response_variable`.

## Tracing failed actions

Every write to Guesty (setting a custom field, checking off a task) and every failed Guesty action is recorded with what Guesty answered. To see it, open **Activity** in the sidebar, or the **Guesty Integration** device page. Entries look like this, and show which automation ran the action:

> **Guesty** Set reservation custom field failed for reservation 6a4611f64d5eacad15bd06e0 (Reservation Access Code) - Guesty answered 400: {"message": "..."}

Entries are kept for as long as your recorder keeps history (10 days by default). They include the values that were sent, so any access codes written to Guesty are stored there too.

The same details are fired as a `guesty_action_result` event, for automations that should react to a failure:

```
action, success, error, status_code, response, device_id,
plus what the action was given (e.g. reservation_id, field, value)
```

`status_code` is only set when a failed action got an answer from Guesty; if Guesty could not be reached, `error` says why. For example, to be notified of any failure:

```yaml
triggers:
  - trigger: event
    event_type: guesty_action_result
    event_data:
      success: false
actions:
  - action: persistent_notification.create
    data:
      title: "Guesty: {{ trigger.event.data.action }} failed"
      message: "{{ trigger.event.data.error }}"
```

## License

[MIT](LICENSE)
