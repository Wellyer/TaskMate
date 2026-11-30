"""
views.py - The Calendar and Statistics tabs.

These widgets only draw. They read the tasks from the TaskManager and never
change them. Text comes from i18n.py, so both tabs follow the chosen language.
"""

import calendar
import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk

from calendar_nav import shift_month, shift_week, week_start
from hijri import format_hijri, hijri_month_label
import i18n
from i18n import t
from stats_layout import layout_statistics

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

        # Arrows: "<" always points back in time. In Arabic time runs right to left,
        # so the "back" arrow is on the right and "forward" is on the left.
        rtl = i18n.is_rtl()
        back = ttk.Button(top_bar, text=">" if rtl else "<", width=3, command=lambda: self._move(-1))
        forward = ttk.Button(top_bar, text="<" if rtl else ">", width=3, command=lambda: self._move(1))
        self.title_label = tk.Label(top_bar, bg=CARD, fg=PRIMARY_DARK, font=(FONT, 14, "bold"))
        first, last = (forward, back) if rtl else (back, forward)
        first.pack(side="left")
        self.title_label.pack(side="left", padx=10)
        last.pack(side="left")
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
    def _move(self, steps):
        """Go forward (positive) or back (negative): by months in month view, by weeks in week view."""
        if self.view_mode == "month":
            self.shown_month, self.selected_day = shift_month(self.shown_month, self.selected_day, steps)
        else:
            self.shown_month, self.selected_day = shift_week(self.selected_day, steps)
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
            start = week_start(self.selected_day)
            end = start + timedelta(days=6)
            self.title_label.config(text=f"{start.strftime('%d %b')} - {end.strftime('%d %b %Y')}")
            self._draw_week(start)
        self._draw_side_list()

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
    """Charts that show progress. The positions come from stats_layout (tested without a window)."""

    ROLE_COLOURS = {
        "title": TEXT, "body": TEXT, "muted": MUTED, "success": SUCCESS, "warning": WARNING,
        "primary": PRIMARY, "progress": PRIMARY, "track": PRIMARY_LIGHT, "border": BORDER,
    }

    def __init__(self, parent, manager):
        super().__init__(parent)
        self.manager = manager
        # The chart is drawn at its full height; a scrollbar shows the parts that do not fit
        self.canvas = tk.Canvas(self, bg=CARD, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        scrollbar_side = "left" if i18n.is_rtl() else "right"
        self.scrollbar.pack(side=scrollbar_side, fill="y", padx=(0, 4) if scrollbar_side == "right" else (4, 0),
                            pady=12)
        self.canvas.pack(side="left" if scrollbar_side == "right" else "right", fill="both",
                         expand=True, padx=(16, 0) if scrollbar_side == "right" else (0, 16), pady=12)
        self.canvas.bind("<Configure>", lambda event: self.refresh())
        # Mouse wheel scrolls while the pointer is over the statistics
        self.canvas.bind("<Enter>", lambda event: self.canvas.bind_all("<MouseWheel>", self._on_wheel))
        self.canvas.bind("<Leave>", lambda event: self.canvas.unbind_all("<MouseWheel>"))

    def _on_wheel(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def refresh(self):
        """Redraw all charts for the current size of the window."""
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        today = date.today()
        tasks = self.manager.tasks
        total = len(tasks)
        completed = sum(1 for task in tasks if task.is_completed())
        subjects = [(name, counts["completed"], counts["pending"])
                    for name, counts in self.manager.subject_summary().items()]
        texts = {
            "no_data": t("stats_no_data"),
            "progress": t("stats_progress"),
            "summary": t("stats_summary", done=completed, total=total,
                         percent=self.manager.completion_percentage()),
            "streak": t("stats_streak", days=self.manager.current_streak(today)),
            "by_subject": t("stats_by_subject"),
            "weekly": t("stats_weekly"),
            "no_subject": t("stats_no_subject"),
            "completed": t("status_Completed"),
            "pending": t("status_Pending"),
        }
        ops, content_height = layout_statistics(
            width, percent=self.manager.completion_percentage(), completed=completed,
            total=total, streak=self.manager.current_streak(today), subjects=subjects,
            weeks=self.manager.weekly_completions(today, weeks=8), rtl=i18n.is_rtl(), texts=texts)
        for op in ops:
            colour = self.ROLE_COLOURS.get(op["role"], TEXT)
            if op["kind"] == "text":
                canvas.create_text(op["x"], op["y"], text=op["text"], anchor=op["anchor"], fill=colour,
                                   font=(FONT, op["size"], "bold" if op["bold"] else "normal"))
            elif op["kind"] == "rect":
                canvas.create_rectangle(op["x1"], op["y1"], op["x2"], op["y2"], fill=colour, outline="")
            elif op["kind"] == "line":
                canvas.create_line(op["x1"], op["y1"], op["x2"], op["y2"], fill=colour)
        # Scroll area = the real extent of everything drawn (Tk measures the text),
        # never less than the layout's estimate, so the bottom is always reachable
        canvas.update_idletasks()
        bbox = canvas.bbox("all")
        bottom = max(content_height, bbox[3] + 20 if bbox else 0)
        canvas.configure(scrollregion=(0, 0, width, bottom))


def hijri_range(start, end, language):
    """Hijri month name(s) covering the dates from start to end, e.g. 'Safar 1448 / Rabi al-Awwal 1448'."""
    first = hijri_month_label(start, language)
    last = hijri_month_label(end, language)
    return first if first == last else f"{first} / {last}"
