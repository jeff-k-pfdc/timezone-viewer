# Time Zone Viewer

A clean desktop app (Tkinter) for viewing live time zone information.

---

## Features

- Live clocks for **Mountain**, **Central**, and **Eastern** time.
- Fast search by city, state, abbreviation, or IANA time zone.
- North America list view with key time zones.
- Automatic refresh every second.

## Tech Stack

- Python 3.11+
- Tkinter (built in)
- `zoneinfo` (standard library)
- `tzlocal`
- `tzdata` (recommended for reliable zone database support)

## Quick Start

Install dependencies:

```bash
py -m pip install tzlocal tzdata
```

Run the app:

```bash
py main.py
```

## Build (Windows Executable)

```bash
py -m PyInstaller --noconfirm --windowed --onefile --name "Time Zone Viewer" main.py
```

## Project Structure

- `main.py` - Application entry point.
- `ui.py` - UI layout, view switching, search interaction, and live refresh loop.
- `timezone_utils.py` - Formatting, lookup logic, and suggestion generation.
- `timezone_data.py` - US city/state/abbreviation mappings.
