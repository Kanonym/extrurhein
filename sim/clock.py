"""Shop calendar: two shifts, Mon-Fri 06:00-22:00 local time. Simulation time = working minutes since T0."""
from datetime import datetime, timedelta, timezone, date
from zoneinfo import ZoneInfo
TZ = ZoneInfo("Europe/Berlin")
T0 = date(2026, 8, 24)              # Monday, start of warm-up
SHOW_FROM, SHOW_TO = date(2026, 10, 5), date(2026, 11, 20)
DAY = 960                           # working minutes per day

def workday(n):
    return T0 + timedelta(days=(n // 5) * 7 + n % 5)

def to_local(m):
    """working minute -> aware local datetime"""
    n, r = divmod(int(m), DAY)
    d = workday(n)
    return datetime(d.year, d.month, d.day, 6, 0, tzinfo=TZ) + timedelta(minutes=r)

def to_utc(m):
    return to_local(m).astimezone(timezone.utc)

def from_date(d, hh=6, mm=0):
    k = (d - T0).days
    n = (k // 7) * 5 + min(k % 7, 5)
    return n * DAY + max(0, min(DAY, (hh - 6) * 60 + mm))
