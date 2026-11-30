"""
views.py - The Calendar and Statistics tabs.

These widgets only draw. They read the tasks from the TaskManager and never
change them. Text comes from i18n.py, so both tabs follow the chosen language.
"""

import calendar
import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk

from hijri import format_hijri, hijri_month_label
import i18n
from i18n import t

# Colours shared with main.py (blue and white theme)
PRIMARY = "#2563EB"
PRIMARY_LIGHT = "#DBEAFE"
PRIMARY_DARK = "#1E40AF"
TEXT = "#0F172A"
MUTED = "#64748B"
BORDER = "#E2E8F0"
CARD = "#FFFFFF"
SUCCESS = "#16A34A"
WARNING = "#D97706"
DANGER = "#DC2626"
FONT = "Segoe UI"

# Calendar weeks start on Sunday
CALENDAR_FIRST_WEEKDAY = 6


def start_anchor():
    """Text alignment at the reading start: 'e' (right) in Arabic, 'w' (left) otherwise."""
    return "e" if i18n.is_rtl() else "w"


class CalendarView(ttk.Frame):
    """A month or week view of the tasks, with the tasks of the selected day listed."""

    def __init__(self, parent, manager):
        super().__init__(parent)
        self.manager = manager
        self.today = date.today()
        self.shown_month = date(self.today.year, self.today.month, 1)
        self.selected_day = self.today
        self.view_mode = "month"
        self._day_cells = {}
        self._build()
        self.refresh()

    # ----- Layout --------------------------------------------------------
    def _build(self):
        top_bar = ttk.Frame(self, style="Card.TFrame", padding=(14, 10))
        top_bar.pack(fill="x", padx=16, pady=(12, 8))

        ttk.Button(top_bar, text="<", width=3, command=lambda: self._move(-1)).pack(side="left")
        self.title_label = tk.Label(top_bar, bg=CARD, fg=PRIMARY_DARK, font=(FONT, 14, "bold"))
        self.title_label.pack(side="left", padx=10)
        ttk.Button(top_bar, text=">", width=3, command=lambda: self._move(1)).pack(side="left")
        ttk.Button(top_bar, text=t("cal_today"), command=self.go_to_today).pack(side="left", padx=(12, 0))

        ttk.Button(top_bar, text=t("cal_view_week"),
                   command=lambda: self.set_view("week")).pack(side="right")
        ttk.Button(top_bar, text=t("cal_view_month"),
                   command=lambda: self.set_view("month")).pack(side="right", padx=(0, 8))

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        body.columnconfigure(0, weight=3, uniform="body")
        body.columnconfigure(1, weight=2, uniform="body")
        body.rowconfigure(0, weight=1)

        # Left side: the calendar grid (month) or the week list (week)
        self.grid_frame = tk.Frame(body, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        self.grid_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Right side: the tasks of the selected day
        side = tk.Frame(body, bg=CARD, highlightthickness=1, highlightbackground=BORDER, padx=14, pady=12)
        side.grid(row=0, column=1, sticky="nsew")
        self.side_title = tk.Label(side, bg=CARD, fg=TEXT, font=(FONT, 11, "bold"), anchor=start_anchor())
        self.side_title.pack(fill="x")
        self.side_list = ttk.Treeview(side, columns=("title", "priority", "status"),
                                      show="headings", height=14)
        self.side_list.heading("title", text=t("col_title"), anchor=start_anchor())
        self.side_list.heading("priority", text=t("col_priority"), anchor=start_anchor())
        self.side_list.heading("status", text=t("col_status"), anchor=start_anchor())
        self.side_list.column("title", width=200, anchor=start_anchor())
        self.side_list.column("priority", width=80, anchor=start_anchor())
        self.side_list.column("status", width=90, anchor=start_anchor())
        if i18n.is_rtl():  # title goes on the right in Arabic
            self.side_list.configure(displaycolumns=("status", "priority", "title"))
        self.side_list.tag_configure("overdue", foreground=DANGER)
        self.side_list.tag_configure("completed", foreground=MUTED)
        self.side_list.pack(fill="both", expand=True, pady=(8, 0))
        self.empty_label = tk.Label(side, bg=CARD, fg=MUTED, font=(FONT, 10), text="")
        self.empty_label.pack(anchor=start_anchor(), pady=(6, 0))

    # ----- Navigation ----------------------------------------------------
    def _move(self, months_or_weeks):
        if self.view_mode == "month":
            year = self.shown_month.year + (self.shown_month.month - 1 + months_or_weeks) // 12
            month = (self.shown_month.month - 1 + months_or_weeks) % 12 + 1
            self.shown_month = date(year, month, 1)
            # Keep the same day number, but never past the end of the new month
            last_day = calendar.monthrange(year, month)[1]
            self.selected_day = date(year, month, min(self.selected_day.day, last_day))
        else:
            self.selected_day = self.selected_day + timedelta(weeks=months_or_weeks)
            self.shown_month = date(self.selected_day.year, self.selected_day.month, 1)
        self.refresh()

    def go_to_today(self):
        self.today = date.today()
        self.shown_month = date(self.today.year, self.today.month, 1)
        self.selected_day = self.today
        self.refresh()

    def set_view(self, mode):
        self.view_mode = mode
        self.refresh()

    def _select_day(self, day):
        self.selected_day = day
        self.refresh()

    # ----- Drawing -------------------------------------------------------
    def refresh(self):
        """Redraw the grid, the title and the list for the selected day or week."""
        self.today = date.today()
        if self.view_mode == "month":
            last_day = date(self.shown_month.year, self.shown_month.month,
                            calendar.monthrange(self.shown_month.year, self.shown_month.month)[1])
            hijri = hijri_range(self.shown_month, last_day, i18n.get_language())
            self.title_label.config(
                text=f"{i18n.month_name(self.shown_month.month)} {self.shown_month.year}  ·  {hijri}")
            self._draw_month()
        else:
            week_start = self._week_start(self.selected_day)
            week_end = week_start + timedelta(days=6)
            self.title_label.config(text=f"{week_start.strftime('%d %b')} - {week_end.strftime('%d %b %Y')}")
            self._draw_week(week_start)
        self._draw_side_list()

    @staticmethod
    def _week_start(day):
        """The Sunday on or before the given day."""
        return day - timedelta(days=(day.weekday() + 1) % 7)

    def _clear_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        self._day_cells = {}

    def _draw_month(self):
        self._clear_grid()
        for column, name in enumerate(i18n.weekday_short_names()):
            tk.Label(self.grid_frame, text=name, bg=PRIMARY_LIGHT, fg=PRIMARY_DARK,
                     font=(FONT, 10, "bold"), pady=6).grid(
                row=0, column=self._grid_column(column), sticky="nsew")
        calendar_grid = calendar.Calendar(firstweekday=CALENDAR_FIRST_WEEKDAY)
        weeks = calendar_grid.monthdatescalendar(self.shown_month.year, self.shown_month.month)
        for row, week in enumerate(weeks, start=1):
            for column, day in enumerate(week):
                self._draw_day_cell(row, self._grid_column(column), day)
        for column in range(7):
            self.grid_frame.columnconfigure(column, weight=1, uniform="days")
        for row in range(len(weeks) + 1):
            self.grid_frame.rowconfigure(row, weight=1, uniform="rows")

    @staticmethod
    def _grid_column(column):
        """Arabic reads right to left, so the first weekday goes on the right."""
        return 6 - column if i18n.is_rtl() else column

    def _draw_day_cell(self, row, column, day):
        in_month = day.month == self.shown_month.month
        tasks = self.manager.tasks_due_between(day, day, include_completed=True)
        pending = [task for task in tasks if not task.is_completed()]
        overdue = [task for task in pending if task.due_date_value() < self.today]

        background = "white" if in_month else "#F7F9FC"
        if day == self.selected_day:
            background = PRIMARY_LIGHT
        cell = tk.Frame(self.grid_frame, bg=background, highlightthickness=1,
                        highlightbackground=BORDER, padx=6, pady=4, cursor="hand2")
        cell.grid(row=row, column=column, sticky="nsew")

        number_colour = TEXT if in_month else "#B0B7C3"
        if day == self.today:
            number_colour = PRIMARY
        number = tk.Label(cell, text=str(day.day), bg=background, fg=number_colour,
                          font=(FONT, 11, "bold" if day == self.today else "normal"))
        number.pack(anchor="ne" if i18n.is_rtl() else "nw")
        if tasks:
            if overdue:
                colour = DANGER
            elif pending:
                colour = WARNING
            else:
                colour = SUCCESS
            count_label = tk.Label(cell, text=f"{len(tasks)}", bg=colour, fg="white",
                                   font=(FONT, 8, "bold"), padx=5)
            count_label.pack(anchor="se" if i18n.is_rtl() else "sw", pady=(4, 0))

        for widget in (cell, number) + ((count_label,) if tasks else ()):
            widget.bind("<Button-1>", lambda event, selected=day: self._select_day(selected))
        self._day_cells[day] = cell

    def _draw_week(self, week_start):
        self._clear_grid()
        columns = ("day", "title", "subject", "priority", "status")
        headings = {"day": t("col_due"), "title": t("col_title"), "subject": t("col_subject"),
                    "priority": t("col_priority"), "status": t("col_status")}
        tree = ttk.Treeview(self.grid_frame, columns=columns, show="headings")
        for column in columns:
            tree.heading(column, text=headings[column], anchor=start_anchor())
            tree.column(column, width=110 if column != "title" else 220, anchor=start_anchor())
        if i18n.is_rtl():  # the day column goes on the right in Arabic
            tree.configure(displaycolumns=tuple(reversed(columns)))
        tree.tag_configure("overdue", foreground=DANGER)
        tree.tag_configure("completed", foreground=MUTED)
        week_end = week_start + timedelta(days=6)
        tasks = self.manager.tasks_due_between(week_start, week_end, include_completed=True)
        for task in tasks:
            day_name = i18n.weekday_short_names()[(task.due_date_value().weekday() + 1) % 7]
            tags = []
            if task.is_completed():
                tags.append("completed")
            elif task.is_overdue(self.today):
                tags.append("overdue")
            tree.insert("", "end", tags=tags, values=(
                f"{day_name} {task.due_date}", task.title, task.subject or "-",
                i18n.t(f"priority_{task.priority}"), i18n.t(f"status_{task.status}")))
        tree.pack(fill="both", expand=True, padx=8, pady=8)

    def _draw_side_list(self):
        day = self.selected_day
        self.side_title.config(text=t("cal_day_title", date=day.isoformat())
                               + "  ·  " + format_hijri(day, i18n.get_language()))
        self.side_list.delete(*self.side_list.get_children())
        tasks = self.manager.tasks_due_between(day, day, include_completed=True)
        for task in tasks:
            tags = []
            if task.is_completed():
                tags.append("completed")
            elif task.is_overdue(self.today):
                tags.append("overdue")
            self.side_list.insert("", "end", tags=tags, values=(
                task.title, i18n.t(f"priority_{task.priority}"), i18n.t(f"status_{task.status}")))
        self.empty_label.config(text="" if tasks else t("cal_day_empty"))


class StatisticsView(ttk.Frame):
    """Charts that show progress: an overall bar, the subjects, and completions per week.

    All drawing goes through _text, _rect and _line, which mirror the layout
    in Arabic (right to left). In English the positions are used as they are.
    """

    MIRROR_ANCHOR = {"nw": "ne", "w": "e", "sw": "se", "ne": "nw", "e": "w", "se": "sw",
                     "n": "n", "s": "s", "center": "center"}

    def __init__(self, parent, manager):
        super().__init__(parent)
        self.manager = manager
        self.canvas = tk.Canvas(self, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=16, pady=12)
        self.canvas.bind("<Configure>", lambda event: self.refresh())
        self._width = 0

    # ----- Drawing helpers that respect the reading direction ----------------
    def _mx(self, x):
        return self._width - x if i18n.is_rtl() else x

    def _anchor(self, anchor):
        return self.MIRROR_ANCHOR[anchor] if i18n.is_rtl() else anchor

    def _text(self, x, y, text, anchor="nw", **options):
        self.canvas.create_text(self._mx(x), y, text=text, anchor=self._anchor(anchor), **options)

    def _rect(self, x1, y1, x2, y2, **options):
        # Tk accepts the corners in either order, so mirroring both is enough
        self.canvas.create_rectangle(self._mx(x1), y1, self._mx(x2), y2, **options)

    def _line(self, x1, y1, x2, y2, **options):
        self.canvas.create_line(self._mx(x1), y1, self._mx(x2), y2, **options)

    # ----- Layout -------------------------------------------------------------
    def refresh(self):
        """Redraw all charts for the current size of the window."""
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        height = max(canvas.winfo_height(), 300)
        self._width = width
        if not self.manager.tasks:
            canvas.create_text(width // 2, height // 2, text=t("stats_no_data"), fill=MUTED,
                               font=(FONT, 12))
            return
        left, right = 30, width - 30
        middle = width // 2
        self._draw_progress(left, 20, right)
        self._draw_subjects(left, middle - 20, 120, height)
        self._draw_weekly(middle + 20, right, 120, height)

    def _draw_progress(self, left, top, right):
        percent = self.manager.completion_percentage()
        completed = sum(1 for task in self.manager.tasks if task.is_completed())
        total = len(self.manager.tasks)
        self._text(left, top, t("stats_progress"), fill=TEXT, font=(FONT, 12, "bold"))
        bar_top = top + 26
        self._rect(left, bar_top, right, bar_top + 22, fill=PRIMARY_LIGHT, outline="")
        span = (right - left) * percent / 100
        if span > 0:  # fills from the logical start (right side in Arabic)
            self._rect(left, bar_top, left + span, bar_top + 22, fill=PRIMARY, outline="")
        self._text(left, bar_top + 40, t("stats_summary", done=completed, total=total, percent=percent),
                   fill=MUTED, font=(FONT, 10))
        streak = self.manager.current_streak(date.today())
        self._text(left, bar_top + 62, t("stats_streak", days=streak),
                   fill=SUCCESS if streak else MUTED, font=(FONT, 10, "bold"))

    def _draw_subjects(self, left, right, top, height):
        self._text(left, top, t("stats_by_subject"), fill=TEXT, font=(FONT, 12, "bold"))
        summary = self.manager.subject_summary()
        # Largest subjects first, at most 8 bars so the chart stays readable
        items = sorted(summary.items(),
                       key=lambda item: -(item[1]["completed"] + item[1]["pending"]))[:8]
        row_top = top + 28
        label_width = 130
        bar_area = max(right - left - label_width - 50, 50)
        biggest = max(counts["completed"] + counts["pending"] for _name, counts in items)
        for name, counts in items:
            label = name or t("stats_no_subject")
            self._text(left, row_top + 9, label[:18], anchor="w", fill=TEXT, font=(FONT, 10))
            x = left + label_width
            for key, colour in (("completed", SUCCESS), ("pending", WARNING)):
                length = bar_area * counts[key] / biggest
                if length > 0:
                    self._rect(x, row_top, x + length, row_top + 18, fill=colour, outline="")
                    x += length
            total = counts["completed"] + counts["pending"]
            self._text(x + 6, row_top + 9, str(total), anchor="w", fill=MUTED, font=(FONT, 9))
            row_top += 26
        legend_y = min(row_top + 6, height - 24)
        self._rect(left, legend_y + 3, left + 12, legend_y + 15, fill=SUCCESS, outline="")
        self._text(left + 18, legend_y + 9, t("status_Completed"), anchor="w", fill=MUTED,
                   font=(FONT, 9))
        self._rect(left + 120, legend_y + 3, left + 132, legend_y + 15, fill=WARNING, outline="")
        self._text(left + 138, legend_y + 9, t("status_Pending"), anchor="w", fill=MUTED,
                   font=(FONT, 9))

    def _draw_weekly(self, left, right, top, height):
        weeks = self.manager.weekly_completions(date.today(), weeks=8)
        self._text(left, top, t("stats_weekly"), fill=TEXT, font=(FONT, 12, "bold"))
        chart_top = top + 40
        baseline = height - 34
        if baseline - chart_top < 60:
            return
        biggest = max([count for _start, count in weeks] + [1])
        slot = (right - left) / len(weeks)
        bar_width = slot * 0.55
        self._line(left, baseline, right, baseline, fill=BORDER)
        for index, (week_start, count) in enumerate(weeks):
            x = left + index * slot + (slot - bar_width) / 2
            bar_height = (baseline - chart_top - 20) * count / biggest
            if count:
                self._rect(x, baseline - bar_height, x + bar_width, baseline, fill=PRIMARY, outline="")
                self._text(x + bar_width / 2, baseline - bar_height - 8, str(count), anchor="s",
                           fill=TEXT, font=(FONT, 9, "bold"))
            self._text(x + bar_width / 2, baseline + 12, week_start.strftime("%d/%m"), anchor="n",
                       fill=MUTED, font=(FONT, 8))


def hijri_range(start, end, language):
    """Hijri month name(s) covering the dates from start to end, e.g. 'Safar 1448 / Rabi al-Awwal 1448'."""
    first = hijri_month_label(start, language)
    last = hijri_month_label(end, language)
    return first if first == last else f"{first} / {last}"
