"""
calendar_nav.py - Date arithmetic for the calendar's navigation (no Tkinter here).

views.CalendarView uses these functions for the arrows, "Today", and the
month and week views. The tests check them directly.
"""

import calendar
from datetime import date, timedelta


def shift_month(shown_month, selected_day, months):
    """Move the shown month by `months` (may be negative).

    The selected day keeps its day number, but never goes past the end of the new month.
    Returns (new_shown_month, new_selected_day).
    """
    total = shown_month.year * 12 + (shown_month.month - 1) + months
    year, month_index = divmod(total, 12)
    month = month_index + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, min(selected_day.day, last_day))


def shift_week(selected_day, weeks):
    """Move the selected day by whole weeks. Returns (shown_month_of_new_day, new_selected_day)."""
    new_selected = selected_day + timedelta(weeks=weeks)
    return date(new_selected.year, new_selected.month, 1), new_selected


def week_start(day):
    """The Sunday on or before the given day (weeks start on Sunday)."""
    return day - timedelta(days=(day.weekday() + 1) % 7)
