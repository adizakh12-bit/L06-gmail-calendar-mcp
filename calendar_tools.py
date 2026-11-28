"""Google Calendar helpers. All times use the Asia/Jerusalem time zone."""

from datetime import date as date_cls, datetime, time, timedelta
from zoneinfo import ZoneInfo

from google_auth import calendar_service

TZ_NAME = "Asia/Jerusalem"
TZ = ZoneInfo(TZ_NAME)
WORK_START = time(9, 0)
WORK_END = time(18, 0)


def _parse(value: str) -> datetime:
    """Parse ISO 8601; times without an offset are taken as Jerusalem time."""
    dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TZ)
    return dt.astimezone(TZ)


def _event_summary(event: dict) -> dict:
    start = event.get("start", {})
    end = event.get("end", {})
    return {
        "id": event.get("id"),
        "title": event.get("summary", "(no title)"),
        "start": start.get("dateTime", start.get("date")),
        "end": end.get("dateTime", end.get("date")),
        "location": event.get("location", ""),
        "all_day": "date" in start,
    }


def list_events(days_ahead: int = 7) -> list[dict]:
    days_ahead = max(1, min(int(days_ahead), 90))
    now = datetime.now(TZ)
    result = calendar_service().events().list(
        calendarId="primary",
        timeMin=now.isoformat(),
        timeMax=(now + timedelta(days=days_ahead)).isoformat(),
        singleEvents=True,
        orderBy="startTime",
        timeZone=TZ_NAME,
        maxResults=250,
    ).execute()
    return [_event_summary(e) for e in result.get("items", [])]


def find_free_slots(date: str, duration_minutes: int = 30) -> dict:
    day = date_cls.fromisoformat(date.strip())
    duration = timedelta(minutes=max(5, int(duration_minutes)))
    day_start = datetime.combine(day, WORK_START, TZ)
    day_end = datetime.combine(day, WORK_END, TZ)
    now = datetime.now(TZ)
    if day_end <= now:
        return {"date": date, "time_zone": TZ_NAME, "free_slots": [],
                "note": "These working hours are already in the past."}
    window_start = max(day_start, now.replace(second=0, microsecond=0))

    result = calendar_service().freebusy().query(body={
        "timeMin": window_start.isoformat(),
        "timeMax": day_end.isoformat(),
        "timeZone": TZ_NAME,
        "items": [{"id": "primary"}],
    }).execute()
    busy = sorted(
        (_parse(b["start"]), _parse(b["end"]))
        for b in result["calendars"]["primary"].get("busy", [])
    )

    slots, cursor = [], window_start
    for busy_start, busy_end in busy:
        if busy_start - cursor >= duration:
            slots.append((cursor, busy_start))
        cursor = max(cursor, busy_end)
    if day_end - cursor >= duration:
        slots.append((cursor, day_end))

    return {
        "date": date,
        "time_zone": TZ_NAME,
        "working_hours": f"{WORK_START:%H:%M}-{WORK_END:%H:%M}",
        "duration_minutes": int(duration.total_seconds() // 60),
        "free_slots": [{"start": s.isoformat(), "end": e.isoformat()}
                       for s, e in slots],
    }


def create_event(title: str, start: str, end: str,
                 description: str = "") -> dict:
    start_dt, end_dt = _parse(start), _parse(end)
    if end_dt <= start_dt:
        raise ValueError("The end time must be after the start time.")

    event = calendar_service().events().insert(calendarId="primary", body={
        "summary": title,
        "description": description,
        "start": {"dateTime": start_dt.isoformat(), "timeZone": TZ_NAME},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": TZ_NAME},
    }).execute()
    return {
        "id": event.get("id"),
        "title": event.get("summary"),
        "start": event.get("start", {}).get("dateTime"),
        "end": event.get("end", {}).get("dateTime"),
        "link": event.get("htmlLink"),
    }
