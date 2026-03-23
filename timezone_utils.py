
from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

from tzlocal import get_localzone_name

from timezone_data import US_STATE_TIMEZONES, US_STATE_ABBREVIATIONS, US_CITY_TIMEZONES

NORTH_AMERICA_CORE_ZONES: tuple[tuple[str, str], ...] = (
    ("Hawaii", "Pacific/Honolulu"),
    ("Alaska", "America/Anchorage"),
    ("Pacific", "America/Los_Angeles"),
    ("Mountain", "America/Denver"),
    ("Central", "America/Chicago"),
    ("Eastern", "America/New_York"),
    ("Atlantic", "America/Halifax"),
)


def normalize_text(text: str) -> str:
    return " ".join(
        text.strip().lower().replace(",", " ").replace("_", " ").replace("/", " ").split()
    )


@lru_cache(maxsize=None)
def get_zoneinfo(zone_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(zone_name)
    except ZoneInfoNotFoundError as exc:
        raise RuntimeError(
            "Time zone data is missing. Run: py -m pip install tzdata tzlocal"
        ) from exc


def get_gmt_offset(dt: datetime) -> str:
    offset = dt.utcoffset()
    if offset is None:
        return "GMT+00:00"

    total_seconds = int(offset.total_seconds())
    sign = "+" if total_seconds >= 0 else "-"
    total_seconds = abs(total_seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    return f"GMT{sign}{hours:02d}:{minutes:02d}"


def format_zone_display(zone_name: str) -> dict:
    now = datetime.now(get_zoneinfo(zone_name))
    return {
        "zone": zone_name,
        "gmt": get_gmt_offset(now),
        "time": now.strftime("%I:%M:%S %p"),
        "date": now.strftime("%A, %B %d, %Y"),
    }


@lru_cache(maxsize=1)
def get_local_zone_name() -> str:
    return get_localzone_name()


def get_local_time_info() -> dict:
    zone_name = get_local_zone_name()
    now = datetime.now(get_zoneinfo(zone_name))
    return {
        "zone": zone_name,
        "gmt": get_gmt_offset(now),
        "time": now.strftime("%I:%M:%S %p"),
        "date": now.strftime("%A, %B %d, %Y"),
    }


@lru_cache(maxsize=1)
def _all_timezones() -> tuple[str, ...]:
    return tuple(sorted(available_timezones()))


@lru_cache(maxsize=1)
def _zone_records() -> tuple[dict, ...]:
    records = []
    for tz in _all_timezones():
        city = tz.split("/")[-1].replace("_", " ")
        parts = [part.replace("_", " ") for part in tz.split("/")]
        records.append(
            {
                "tz": tz,
                "norm_tz": normalize_text(tz),
                "city": city,
                "norm_city": normalize_text(city),
                "parts": parts,
                "norm_parts": tuple(normalize_text(part) for part in parts),
            }
        )
    return tuple(records)


@lru_cache(maxsize=1)
def _exact_indexes() -> tuple[dict, dict]:
    tz_exact: dict[str, tuple[str, str]] = {}
    city_exact: dict[str, tuple[str, str]] = {}

    for record in _zone_records():
        tz_exact.setdefault(record["norm_tz"], (record["tz"], f"Time Zone: {record['tz']}"))
        city_exact.setdefault(record["norm_city"], (record["tz"], f"Matched: {record['city']}"))
        for part, norm_part in zip(record["parts"], record["norm_parts"]):
            city_exact.setdefault(norm_part, (record["tz"], f"Matched: {record['parts'][-1]}"))

    return tz_exact, city_exact


@lru_cache(maxsize=1)
def build_worldwide_suggestions() -> list[str]:
    suggestions: set[str] = set()

    for city in US_CITY_TIMEZONES:
        suggestions.add(city.title())

    for state in US_STATE_TIMEZONES:
        suggestions.add(state.title())

    for abbr in US_STATE_ABBREVIATIONS:
        suggestions.add(abbr.upper())

    for record in _zone_records():
        tz = record["tz"]
        suggestions.add(tz)
        suggestions.add(tz.replace("_", " "))
        for part in record["parts"]:
            suggestions.add(part)

    return sorted(suggestions, key=str.lower)


def get_north_america_timezones_snapshot() -> list[dict]:
    now_utc = datetime.now(get_zoneinfo("UTC"))
    items = []
    for label, zone in NORTH_AMERICA_CORE_ZONES:
        dt = now_utc.astimezone(get_zoneinfo(zone))
        items.append(
            {
                "label": label,
                "zone": zone,
                "time": dt.strftime("%I:%M:%S %p").lstrip("0"),
                "sort_key": (dt.utcoffset().total_seconds(), zone.lower()),
            }
        )

    items.sort(key=lambda item: item["sort_key"])
    return items


def find_timezone(query: str):
    q = normalize_text(query)
    if not q:
        return None

    if q in US_CITY_TIMEZONES:
        tz = US_CITY_TIMEZONES[q]
        return tz, f"City: {q.title()}"

    if q in US_STATE_TIMEZONES:
        tz = US_STATE_TIMEZONES[q]
        return tz, f"State: {q.title()}"

    if q in US_STATE_ABBREVIATIONS:
        state_name = US_STATE_ABBREVIATIONS[q]
        tz = US_STATE_TIMEZONES[state_name]
        return tz, f"State: {state_name.title()}"

    tz_exact, city_exact = _exact_indexes()

    if q in tz_exact:
        return tz_exact[q]

    if q in city_exact:
        return city_exact[q]

    city_matches = []
    id_matches = []

    for record in _zone_records():
        if q in record["norm_city"]:
            city_matches.append((record["city"].lower(), record["tz"], record["city"]))
        elif q in record["norm_tz"]:
            id_matches.append(record["tz"])

    if city_matches:
        city_matches.sort()
        _, tz, city = city_matches[0]
        return tz, f"Matched: {city}"

    if id_matches:
        id_matches.sort()
        tz = id_matches[0]
        return tz, f"Time Zone: {tz}"

    return None
