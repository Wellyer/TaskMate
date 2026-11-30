"""
main.py - TaskMate, a student task manager with a Tkinter interface.

Run with:  python main.py

The interface only handles user interaction and layout. All task rules live
in task_manager.py, all file reading/writing lives in storage.py, and all
visible text comes from i18n.py (English and Arabic).
"""

import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

import backup
import exporter
import os
import i18n
import storage
from backup import BackupError
from i18n import LANGUAGES, t
from task_manager import (
    DATE_FORMAT,
    PRIORITIES,
    STATUSES,
    TaskManager,
    TaskValidationError,
    validate_task_fields,
)
from hijri import format_hijri
from views import CalendarView, StatisticsView

WINDOW_SIZE = "1120x720"
MIN_WINDOW_SIZE = (940, 600)

# Modern colour scheme: slate neutrals with a blue accent
COLORS = {
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "primary_dark": "#1E40AF",
    "primary_light": "#DBEAFE",
    "selection": "#DBEAFE",
    "background": "#F1F5F9",
    "card": "#FFFFFF",
    "surface_alt": "#F8FAFC",
    "text": "#0F172A",
    "muted": "#64748B",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "header": "#0F1B3D",
    "header_pill": "#1E2B52",
    "header_text": "#CBD5E1",
    "header_sub": "#94A3B8",
    "warning": "#D97706",
    "danger": "#DC2626",
    "danger_soft": "#FEE2E2",
    "success": "#16A34A",
    "disabled": "#93C5FD",
}
FONT_FAMILY = "Segoe UI"  # Standard Windows font (supports Arabic); Tk falls back elsewhere

FILTER_ALL = "All"  # internal value meaning "no filter"
BANNER_COLOURS = {"background": "#FEF3C7", "accent": "#D97706", "text": "#92400E",
                  "button": "#FFFBEB", "button_hover": "#FDE68A"}
REFRESH_INTERVAL_MS = 60_000  # re-check overdue tasks every minute (the day can change while open)
TABLE_COLUMNS = ("title", "subject", "due", "priority", "status")
ARROW_UP = "▲"
ARROW_DOWN = "▼"


# ----- Small helpers for layout and language ---------------------------
def start_side():
    """'left' normally, 'right' in Arabic (where the reading start is on the right)."""
    return "right" if i18n.is_rtl() else "left"


def end_side():
    return "left" if i18n.is_rtl() else "right"


def text_anchor():
    return "e" if i18n.is_rtl() else "w"


def text_justify():
    return "right" if i18n.is_rtl() else "left"


def priority_label(key):
    return t(f"priority_{key}")


def status_label(key):
    return t(f"status_{key}")


def error_text(error):
    """Turn a TaskValidationError into a message in the current language."""
    return t(error.key, **error.params)


def notice_text(notice):
    """Turn a storage Notice into a message in the current language."""
    params = dict(notice.params)
    if "backup_path" in params:
        backup_path = params.pop("backup_path")
        params["backup_note"] = t("warn_backup_note", path=backup_path) if backup_path else ""
    return t(notice.key, **params)


class TaskDialog:
    """A pop-up window used to add or edit a task.

    After the window closes, self.result holds the cleaned field values,
    or None if the user cancelled.
    """

    def __init__(self, parent, heading, task=None):
        self.result = None
        self.window = tk.Toplevel(parent)
        self.window.title(heading)
        self.window.configure(bg=COLORS["card"])
        self.window.transient(parent)
        self.window.resizable(False, False)
        self.window.protocol("WM_DELETE_WINDOW", self._on_cancel)

        # Pre-fill the form with the existing task, or sensible defaults for a new one
        if task is None:
            initial = {
                "title": "", "subject": "", "due_date": date.today().strftime(DATE_FORMAT),
                "priority": "Medium", "status": "Pending", "description": "",
            }
        else:
            initial = {
                "title": task.title, "subject": task.subject, "due_date": task.due_date,
                "priority": task.priority, "status": task.status, "description": task.description,
            }

        self.title_var = tk.StringVar(value=initial["title"])
        self.subject_var = tk.StringVar(value=initial["subject"])
        self.due_var = tk.StringVar(value=initial["due_date"])

        body = ttk.Frame(self.window, style="Card.TFrame", padding=(24, 20))
        body.pack(fill="both", expand=True)
        # In Arabic the labels sit on the right and the inputs on the left
        self.label_column = 1 if i18n.is_rtl() else 0
        self.input_column = 0 if i18n.is_rtl() else 1
        body.columnconfigure(self.input_column, weight=1)

        ttk.Label(body, text=heading, style="DialogTitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky=text_anchor(), pady=(0, 14))

        self.title_entry = ttk.Entry(body, textvariable=self.title_var, width=42,
                                     justify=text_justify())
        self._add_row(body, 1, t("field_title"), self.title_entry)
        self.subject_entry = ttk.Entry(body, textvariable=self.subject_var,
                                       justify=text_justify())
        self._add_row(body, 2, t("field_subject"), self.subject_entry)

        self.due_entry = ttk.Entry(body, textvariable=self.due_var, justify=text_justify())
        self._add_row(body, 3, t("field_due"), self.due_entry)
        ttk.Label(body, text=t("due_hint"), style="Hint.TLabel").grid(
            row=4, column=self.input_column, sticky=text_anchor(), pady=(0, 8))

        self.priority_box = ttk.Combobox(body, values=[priority_label(p) for p in PRIORITIES],
                                         state="readonly", justify=text_justify())
        self.priority_box.current(PRIORITIES.index(initial["priority"]))
        self._add_row(body, 5, t("field_priority"), self.priority_box)

        self.status_box = ttk.Combobox(body, values=[status_label(s) for s in STATUSES],
                                       state="readonly", justify=text_justify())
        self.status_box.current(STATUSES.index(initial["status"]))
        self._add_row(body, 6, t("field_status"), self.status_box)

        ttk.Label(body, text=t("field_description"), style="Field.TLabel").grid(
            row=7, column=self.label_column, sticky="n" if not i18n.is_rtl() else "ne",
            padx=(0, 14) if not i18n.is_rtl() else (14, 0), pady=(6, 0))
        self.description_text = tk.Text(
            body, width=42, height=5, wrap="word", relief="solid", borderwidth=1,
            highlightthickness=0, font=(FONT_FAMILY, 10), padx=6, pady=6)
        self.description_text.grid(row=7, column=self.input_column, sticky="ew", pady=(6, 0))
        self.description_text.insert("1.0", initial["description"])
        self.description_text.tag_configure("align", justify=text_justify())
        self.description_text.tag_add("align", "1.0", "end")

        button_row = ttk.Frame(body, style="Card.TFrame")
        button_row.grid(row=8, column=0, columnspan=2, sticky="e" if not i18n.is_rtl() else "w",
                        pady=(22, 0))
        ttk.Button(button_row, text=t("cancel"), command=self._on_cancel).pack(
            side=end_side(), padx=(8, 0))
        ttk.Button(button_row, text=t("save_task"), style="Accent.TButton",
                   command=self._on_save).pack(side=start_side())

        # Enter saves from the single-line fields; Enter in the description adds a new line
        for entry in (self.title_entry, self.subject_entry, self.due_entry):
            entry.bind("<Return>", lambda event: self._on_save())
        self.window.bind("<Escape>", lambda event: self._on_cancel())

        # Show the dialog, then make it modal so the main window waits for it
        self.window.update_idletasks()
        self._center_over(parent)
        self.window.wait_visibility()
        self.window.grab_set()
        self.window.focus_set()

    def _add_row(self, parent, row, label_text, widget):
        ttk.Label(parent, text=label_text, style="Field.TLabel").grid(
            row=row, column=self.label_column, sticky=text_anchor(),
            padx=(0, 14) if not i18n.is_rtl() else (14, 0), pady=6)
        widget.grid(row=row, column=self.input_column, sticky="ew", pady=6, ipady=3)

    def _center_over(self, parent):
        width = self.window.winfo_reqwidth()
        height = self.window.winfo_reqheight()
        x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - height) // 3
        self.window.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _on_save(self):
        description = self.description_text.get("1.0", "end-1c")
        priority_index = self.priority_box.current()
        status_index = self.status_box.current()
        try:
            self.result = validate_task_fields(
                title=self.title_var.get(),
                description=description,
                subject=self.subject_var.get(),
                due_date=self.due_entry.get(),
                priority=PRIORITIES[priority_index] if priority_index >= 0 else "Medium",
                status=STATUSES[status_index] if status_index >= 0 else "Pending",
            )
        except TaskValidationError as error:
            # Keep the dialog open so the user can correct the value
            messagebox.showerror(t("title_invalid_input"), error_text(error), parent=self.window)
            return
        self.window.grab_release()
        self.window.destroy()

    def _on_cancel(self):
        self.result = None
        self.window.grab_release()
        self.window.destroy()

    def show(self):
        """Wait until the dialog is closed and return the result."""
        self.window.wait_window()
        return self.result


class TaskMateApp:
    """The main application window."""

    def __init__(self, root, show_reminder_popups=True):
        self.root = root
        self.data_path = storage.get_default_data_path()
        # Pop-up reminders can be turned off (the automated window check does this)
        self.show_reminder_popups = show_reminder_popups
        # Reminder banner: the set of tasks the user hid for this session
        self._dismissed_reminders = None

        # Use the language the user chose last time
        self.language = storage.load_language()
        i18n.set_language(self.language)

        # Load saved tasks (never crashes on missing or broken files)
        loaded_tasks, load_notice = storage.load_tasks(self.data_path)
        self.manager = TaskManager(loaded_tasks)

        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(*MIN_WINDOW_SIZE)

        # Filter and sort settings. Filters hold internal values (e.g. "Pending"),
        # never translated text, so they work in every language.
        self.status_filter = FILTER_ALL
        self.priority_filter = FILTER_ALL
        self.search_var = tk.StringVar(value="")
        self.sort_ascending = True
        self.sort_button_text = tk.StringVar()

        self._configure_styles()
        self.build_ui()

        # Refresh the list whenever the search text changes
        self.search_var.trace_add("write", lambda *args: self.show_tasks())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._refresh_job = None
        self._refresh_overdue()
        self._check_reminder_popups()

        if load_notice:
            messagebox.showwarning(t("title_data_warning"), notice_text(load_notice),
                                   parent=self.root)

    # ----- Styling -------------------------------------------------------
    def _configure_styles(self):
        """Set up the colours, fonts and widget styles used by the ttk widgets."""
        C = COLORS
        style = ttk.Style(self.root)
        style.theme_use("clam")  # 'clam' theme allows custom colours on all systems

        style.configure(".", font=(FONT_FAMILY, 10), background=C["background"], foreground=C["text"])
        style.configure("TFrame", background=C["background"])
        style.configure("Card.TFrame", background=C["card"])
        style.configure("TLabel", background=C["background"], foreground=C["text"])
        style.configure("Card.TLabel", background=C["card"], foreground=C["text"])
        style.configure("Field.TLabel", background=C["card"], foreground=C["text"],
                        font=(FONT_FAMILY, 10, "bold"))
        style.configure("Hint.TLabel", background=C["card"], foreground=C["muted"],
                        font=(FONT_FAMILY, 8))
        style.configure("DialogTitle.TLabel", background=C["card"], foreground=C["text"],
                        font=(FONT_FAMILY, 16, "bold"))
        style.configure("Muted.TLabel", background=C["background"], foreground=C["muted"],
                        font=(FONT_FAMILY, 9))
        style.configure("Heading.TLabel", background=C["background"], foreground=C["text"],
                        font=(FONT_FAMILY, 13, "bold"))

        # Buttons: flat and light by default, with clear hover and press feedback
        style.configure("TButton", padding=(14, 7), background=C["card"], foreground=C["text"],
                        bordercolor=C["border_strong"], lightcolor=C["card"],
                        darkcolor=C["border_strong"], focusthickness=0, relief="flat")
        style.map("TButton",
                  background=[("pressed", C["border"]), ("active", C["surface_alt"])],
                  bordercolor=[("active", C["primary"])])
        style.configure("Accent.TButton", background=C["primary"], foreground="white",
                        font=(FONT_FAMILY, 10, "bold"), padding=(18, 8), borderwidth=0,
                        lightcolor=C["primary"], darkcolor=C["primary"], bordercolor=C["primary"])
        style.map("Accent.TButton",
                  background=[("pressed", C["primary_dark"]), ("active", C["primary_hover"]),
                              ("disabled", C["disabled"])],
                  foreground=[("disabled", "white")])
        style.configure("Danger.TButton", background=C["card"], foreground=C["danger"],
                        font=(FONT_FAMILY, 10, "bold"), padding=(18, 8),
                        bordercolor=C["danger_soft"], lightcolor=C["card"],
                        darkcolor=C["danger_soft"])
        style.map("Danger.TButton",
                  background=[("pressed", C["danger_soft"]), ("active", C["danger_soft"]),
                              ("disabled", C["card"])],
                  foreground=[("disabled", C["border_strong"])])

        # Inputs
        style.configure("TEntry", padding=(8, 6), fieldbackground=C["card"],
                        bordercolor=C["border_strong"], lightcolor=C["border_strong"],
                        darkcolor=C["border_strong"])
        style.map("TEntry", bordercolor=[("focus", C["primary"])],
                  lightcolor=[("focus", C["primary"])], darkcolor=[("focus", C["primary"])])
        style.configure("TCombobox", padding=(8, 5), fieldbackground=C["card"],
                        background=C["card"], bordercolor=C["border_strong"],
                        arrowcolor=C["muted"], lightcolor=C["border_strong"],
                        darkcolor=C["border_strong"])
        style.map("TCombobox", bordercolor=[("focus", C["primary"])],
                  fieldbackground=[("readonly", C["card"])])

        # Tabs: the selected tab looks attached to the page
        style.configure("TNotebook", background=C["background"], borderwidth=0,
                        tabmargins=(0, 0, 0, 0))
        style.configure("TNotebook.Tab", padding=(22, 9), background=C["background"],
                        foreground=C["muted"], font=(FONT_FAMILY, 10, "bold"), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", C["card"]), ("active", C["surface_alt"])],
                  foreground=[("selected", C["primary"]), ("active", C["text"])])

        # Table: roomy rows, soft header, soft selection
        style.configure("Treeview", background=C["card"], fieldbackground=C["card"],
                        foreground=C["text"], rowheight=40, bordercolor=C["card"],
                        lightcolor=C["card"], darkcolor=C["card"], font=(FONT_FAMILY, 10))
        style.configure("Treeview.Heading", background=C["surface_alt"], foreground=C["muted"],
                        font=(FONT_FAMILY, 9, "bold"), padding=(10, 9), relief="flat",
                        borderwidth=0)
        style.map("Treeview", background=[("selected", C["selection"])],
                  foreground=[("selected", C["primary_dark"])])
        style.map("Treeview.Heading", background=[("active", C["border"])])

        style.configure("Vertical.TScrollbar", background=C["border"],
                        troughcolor=C["card"], bordercolor=C["card"], arrowcolor=C["muted"])

        style.configure("TSeparator", background=C["border"])

        # Buttons inside the amber reminder banner: same colour family, readable text
        style.configure("Banner.TButton", background=BANNER_COLOURS["button"],
                        foreground=BANNER_COLOURS["text"], bordercolor=BANNER_COLOURS["accent"],
                        lightcolor=BANNER_COLOURS["button"], darkcolor=BANNER_COLOURS["accent"],
                        font=(FONT_FAMILY, 9, "bold"), padding=(12, 4))
        style.map("Banner.TButton",
                  background=[("pressed", BANNER_COLOURS["accent"]),
                              ("active", BANNER_COLOURS["button_hover"])],
                  foreground=[("pressed", "white")])

    # ----- Layout --------------------------------------------------------
    def build_ui(self):
        """(Re)build every widget using the current language and direction.

        Called at startup and again whenever the language is changed.
        """
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.title(f"{t('app_name')} - {t('app_subtitle')}")
        self.root.configure(bg=COLORS["background"])

        self._build_menu()
        self._build_header()
        self._build_dashboard()
        self._build_reminder_banner()
        self._build_status_bar()      # packed before the tabs so it always stays visible
        self._build_tabs()
        self.show_tasks()

    def _build_menu(self):
        """Tools menu: export and backup."""
        menubar = tk.Menu(self.root)
        tools = tk.Menu(menubar, tearoff=0)
        export_menu = tk.Menu(tools, tearoff=0)
        export_menu.add_command(label=t("export_csv"), command=lambda: self.export_tasks("csv"))
        export_menu.add_command(label=t("export_excel"), command=lambda: self.export_tasks("xlsx"))
        export_menu.add_command(label=t("export_pdf"), command=lambda: self.export_tasks("pdf"))
        backup_menu = tk.Menu(tools, tearoff=0)
        backup_menu.add_command(label=t("backup_create"), command=self.create_backup_now)
        backup_menu.add_command(label=t("backup_restore"), command=self.restore_from_backup)
        tools.add_cascade(label=t("menu_export"), menu=export_menu)
        tools.add_cascade(label=t("menu_backup"), menu=backup_menu)
        menubar.add_cascade(label=t("menu_tools"), menu=tools)
        self.root.config(menu=menubar)

    def _build_tabs(self):
        """Three tabs: Tasks, Calendar and Statistics."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(4, 6))

        self.tasks_tab = ttk.Frame(self.notebook)
        self._build_toolbar()
        self._build_task_table()
        self._build_action_bar()
        self.calendar_view = CalendarView(self.notebook, self.manager)
        self.stats_view = StatisticsView(self.notebook, self.manager)

        # In Arabic the first tab sits on the right
        tabs = [(self.tasks_tab, "tab_tasks"), (self.calendar_view, "tab_calendar"),
                (self.stats_view, "tab_statistics")]
        for tab, key in (reversed(tabs) if i18n.is_rtl() else tabs):
            self.notebook.add(tab, text=t(key))

        self.notebook.bind("<<NotebookTabChanged>>", lambda event: self._update_calendar_and_stats())
        # Always start on the Tasks tab (in Arabic it is not the first tab in the notebook)
        self.notebook.select(self.tasks_tab)

    def _build_reminder_banner(self):
        """A soft amber strip that lists how many tasks are due soon or overdue.

        It is shown only when there is something to remind about.
        """
        self.banner = tk.Frame(self.root, bg=BANNER_COLOURS["background"], padx=16, pady=10)
        # Coloured edge on the reading-start side
        tk.Frame(self.banner, bg=BANNER_COLOURS["accent"], width=4).pack(side=start_side(), fill="y")
        self.banner_text = tk.Label(self.banner, bg=BANNER_COLOURS["background"],
                                    fg=BANNER_COLOURS["text"], font=(FONT_FAMILY, 10, "bold"))
        self.banner_text.pack(side=start_side(), padx=(12, 0))
        ttk.Button(self.banner, text=t("reminder_hide"), style="Banner.TButton",
                   command=self._dismiss_reminders).pack(side=end_side(), padx=(8, 0))
        ttk.Button(self.banner, text=t("reminder_show"), style="Banner.TButton",
                   command=lambda: self.notebook.select(self.tasks_tab)).pack(side=end_side())

    def _build_header(self):
        """Dark top bar with the app name, today's date and the language choice."""
        header = tk.Frame(self.root, bg=COLORS["header"], padx=28, pady=16)
        header.pack(fill="x")

        brand = tk.Frame(header, bg=COLORS["header"])
        brand.pack(side=start_side())
        tk.Label(brand, text=t("app_name"), bg=COLORS["header"], fg="white",
                 font=(FONT_FAMILY, 18, "bold")).pack(anchor=text_anchor())
        tk.Label(brand, text=t("app_subtitle"), bg=COLORS["header"], fg=COLORS["header_sub"],
                 font=(FONT_FAMILY, 9)).pack(anchor=text_anchor())

        right = tk.Frame(header, bg=COLORS["header"])
        right.pack(side=end_side())
        today_text = f"{date.today().isoformat()}  ·  {format_hijri(date.today(), i18n.get_language())}"
        tk.Label(right, text=today_text, bg=COLORS["header_pill"],
                 fg=COLORS["header_text"], font=(FONT_FAMILY, 9), padx=12, pady=5).pack(
            side=end_side(), padx=(16, 0))

        # Language choice: names are always shown in their own language
        codes = list(LANGUAGES)
        self.language_box = ttk.Combobox(right, values=[LANGUAGES[code] for code in codes],
                                         state="readonly", width=10)
        self.language_box.current(codes.index(self.language))
        self.language_box.pack(side=end_side())
        self.language_box.bind("<<ComboboxSelected>>",
                               lambda event: self.change_language(codes[self.language_box.current()]))

        # A thin accent line under the header
        tk.Frame(self.root, bg=COLORS["primary"], height=3).pack(fill="x")

    def _build_dashboard(self):
        """Four statistic cards: Total, Pending, Completed, Overdue. Each has a coloured top edge."""
        dashboard = ttk.Frame(self.root, padding=(20, 18, 20, 6))
        dashboard.pack(fill="x")
        self.stat_labels = {}
        cards = [
            ("total", "stat_total", COLORS["primary"]),
            ("pending", "stat_pending", COLORS["warning"]),
            ("completed", "stat_completed", COLORS["success"]),
            ("overdue", "stat_overdue", COLORS["danger"]),
        ]
        for order, (key, caption_key, colour) in enumerate(cards):
            # In Arabic the first card goes on the right
            column_index = len(cards) - 1 - order if i18n.is_rtl() else order
            card = tk.Frame(dashboard, bg=COLORS["card"], highlightthickness=1,
                            highlightbackground=COLORS["border"])
            card.grid(row=0, column=column_index, sticky="nsew",
                      padx=(0 if column_index == 0 else 14, 0))
            dashboard.columnconfigure(column_index, weight=1, uniform="cards")
            tk.Frame(card, bg=colour, height=4).pack(fill="x")
            body = tk.Frame(card, bg=COLORS["card"], padx=18, pady=12)
            body.pack(fill="both", expand=True)
            tk.Label(body, text=t(caption_key), bg=COLORS["card"], fg=COLORS["muted"],
                     font=(FONT_FAMILY, 9, "bold")).pack(anchor=text_anchor())
            value_label = tk.Label(body, text="0", bg=COLORS["card"], fg=COLORS["text"],
                                   font=(FONT_FAMILY, 24, "bold"))
            value_label.pack(anchor=text_anchor())
            self.stat_labels[key] = value_label

    def _build_toolbar(self):
        """Search box plus filter and sort controls, on a white card."""
        toolbar = tk.Frame(self.tasks_tab, bg=COLORS["card"], highlightthickness=1,
                           highlightbackground=COLORS["border"], padx=16, pady=12)
        toolbar.pack(fill="x", padx=4, pady=(12, 8))

        def label(text, padx=(0, 0)):
            tk.Label(toolbar, text=text, bg=COLORS["card"], fg=COLORS["muted"],
                     font=(FONT_FAMILY, 9, "bold")).pack(side=start_side(), padx=padx)

        label(t("search"))
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=28,
                                 justify=text_justify())
        search_entry.pack(side=start_side(), padx=(8, 4), ipady=2)
        search_entry.bind("<Escape>", lambda event: self.search_var.set(""))

        label(t("status"), padx=(18, 6))
        status_keys = [FILTER_ALL, *STATUSES]
        self.status_box = ttk.Combobox(toolbar, values=[t("all")] + [status_label(s) for s in STATUSES],
                                       state="readonly", width=12)
        self.status_box.current(status_keys.index(self.status_filter))
        self.status_box.pack(side=start_side())
        self.status_box.bind("<<ComboboxSelected>>", lambda event: self._on_status_filter(status_keys))

        label(t("priority"), padx=(18, 6))
        priority_keys = [FILTER_ALL, *PRIORITIES]
        self.priority_box = ttk.Combobox(toolbar, values=[t("all")] + [priority_label(p) for p in PRIORITIES],
                                         state="readonly", width=10)
        self.priority_box.current(priority_keys.index(self.priority_filter))
        self.priority_box.pack(side=start_side())
        self.priority_box.bind("<<ComboboxSelected>>", lambda event: self._on_priority_filter(priority_keys))

        ttk.Button(toolbar, text=t("clear_filters"), command=self.clear_filters).pack(side=end_side())
        ttk.Button(toolbar, textvariable=self.sort_button_text,
                   command=self.toggle_sort).pack(side=end_side(), padx=(0, 10))
        self._update_sort_button_text()

    def _build_task_table(self):
        table_card = tk.Frame(self.tasks_tab, bg=COLORS["card"], highlightthickness=1,
                              highlightbackground=COLORS["border"])
        table_card.pack(fill="both", expand=True, padx=4, pady=(0, 8))
        table_frame = ttk.Frame(table_card, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True, padx=1, pady=1)

        # In Arabic the columns run right to left
        columns = self._column_order()
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                 selectmode="browse")
        widths = {"title": 340, "subject": 170, "due": 150, "priority": 100, "status": 110}
        headings = {"title": "col_title", "subject": "col_subject", "due": "col_due",
                    "priority": "col_priority", "status": "col_status"}
        for column in columns:
            self.tree.heading(column, text=t(headings[column]), anchor=text_anchor())
            self.tree.column(column, width=widths[column], anchor=text_anchor(),
                             stretch=column == "title")

        # Row tags: zebra stripes, overdue tasks in red, completed tasks in grey
        self.tree.tag_configure("stripe", background=COLORS["surface_alt"])
        self.tree.tag_configure("overdue", foreground=COLORS["danger"])
        self.tree.tag_configure("completed", foreground=COLORS["muted"])

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=start_side(), fill="both", expand=True)
        scrollbar.pack(side=end_side(), fill="y")

        self.tree.bind("<Double-1>", lambda event: self.edit_task())
        self.tree.bind("<Return>", lambda event: self.edit_task())
        self.tree.bind("<Delete>", lambda event: self.delete_task())
        self.tree.bind("<<TreeviewSelect>>", lambda event: self._update_action_buttons())

    def _column_order(self):
        return list(reversed(TABLE_COLUMNS)) if i18n.is_rtl() else list(TABLE_COLUMNS)

    def _build_action_bar(self):
        action_bar = ttk.Frame(self.tasks_tab)
        action_bar.pack(fill="x", padx=4, pady=(4, 10))

        ttk.Button(action_bar, text=t("add_task"), style="Accent.TButton",
                   command=self.add_task).pack(side=start_side())
        ttk.Button(action_bar, text=t("edit_task"), command=self.edit_task).pack(
            side=start_side(), padx=(10, 0))
        self.complete_button = ttk.Button(action_bar, text=t("mark_complete"),
                                          command=self.complete_task)
        self.complete_button.pack(side=start_side(), padx=(10, 0))
        ttk.Button(action_bar, text=t("delete_task"), style="Danger.TButton",
                   command=self.delete_task).pack(side=start_side(), padx=(10, 0))

        # Autosave indicator: a green dot followed by the note
        note = ttk.Frame(action_bar)
        note.pack(side=end_side())
        tk.Label(note, text="●", bg=COLORS["background"], fg=COLORS["success"],
                 font=(FONT_FAMILY, 9)).pack(side=start_side())
        ttk.Label(note, text=t("autosave_note"), style="Muted.TLabel").pack(side=start_side(), padx=(6, 0))

    def _build_status_bar(self):
        ttk.Separator(self.root, orient="horizontal").pack(fill="x", side="bottom")
        self.status_var = tk.StringVar()
        status_bar = ttk.Label(self.root, textvariable=self.status_var, style="Muted.TLabel",
                               padding=(20, 8, 20, 8), anchor=text_anchor(),
                               justify=text_justify())
        status_bar.pack(fill="x", side="bottom")

    # ----- Language ------------------------------------------------------
    def change_language(self, code):
        """Switch the interface language, remember it, and redraw the window."""
        i18n.set_language(code)
        self.language = code
        try:
            storage.save_language(code)
        except OSError:
            pass  # The language still changes for this session even if it cannot be remembered
        self.build_ui()

    # ----- Actions -------------------------------------------------------
    def _selected_task_id(self):
        """Return the id of the selected task, or None (and show a message)."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo(t("title_no_selection"), t("msg_no_selection"), parent=self.root)
            return None
        return int(selection[0])

    def _selected_task(self):
        task_id = self._selected_task_id()
        if task_id is None:
            return None
        return self.manager.find_task(task_id)

    def save_tasks(self):
        """Write all tasks to the JSON file. Returns True if saving worked."""
        try:
            storage.save_tasks(self.manager.tasks, self.data_path)
            return True
        except OSError as error:
            messagebox.showerror(t("title_save_failed"), t("msg_save_failed", error=error),
                                 parent=self.root)
            return False

    def show_tasks(self):
        """Refresh the task list, dashboard and status bar using the current filters."""
        if not hasattr(self, "tree"):
            return  # The window is not built yet
        previously_selected = self.tree.selection()

        self.tree.delete(*self.tree.get_children())
        today = date.today()
        visible_tasks = self.manager.show_tasks(
            status_filter=self.status_filter,
            priority_filter=self.priority_filter,
            search_text=self.search_var.get(),
            sort_ascending=self.sort_ascending,
        )
        for index, task in enumerate(visible_tasks):
            tags = ["stripe"] if index % 2 else []  # zebra stripes (listed first, so other tags win)
            if task.is_overdue(today):
                tags.append("overdue")
            elif task.is_completed():
                tags.append("completed")
            cells = {
                "title": task.title,
                "subject": task.subject or "-",
                "due": task.due_date,
                "priority": priority_label(task.priority),
                "status": status_label(task.status),
            }
            self.tree.insert("", "end", iid=str(task.task_id), tags=tags,
                             values=[cells[column] for column in self._column_order()])

        # Keep the previously selected task highlighted if it is still visible
        for item_id in previously_selected:
            if self.tree.exists(item_id):
                self.tree.selection_set(item_id)
                self.tree.see(item_id)

        self._update_dashboard()
        self.status_var.set(t("status_bar", shown=len(visible_tasks),
                              total=len(self.manager.tasks), path=self.data_path))
        self._update_action_buttons()
        self._update_reminder_banner()
        self._update_calendar_and_stats()

    def _update_calendar_and_stats(self):
        """Redraw the calendar and charts so they match the latest tasks."""
        calendar_view = getattr(self, "calendar_view", None)
        stats_view = getattr(self, "stats_view", None)
        if calendar_view is not None:
            calendar_view.refresh()
        if stats_view is not None:
            stats_view.refresh()

    def _update_reminder_banner(self):
        """Show the banner while there are due or overdue tasks the user has not hidden."""
        if not hasattr(self, "banner"):
            return
        upcoming = self.manager.upcoming_reminders(date.today())
        ids = tuple(task.task_id for task in upcoming)
        if not ids or ids == self._dismissed_reminders:
            self.banner.pack_forget()
            return
        self.banner_text.config(text=t("reminder_banner", count=len(ids)))
        self.banner.pack(fill="x", padx=20, pady=(0, 6), before=self.notebook)

    def _dismiss_reminders(self):
        """Hide the banner until the list of due tasks changes."""
        self._dismissed_reminders = tuple(task.task_id for task in
                                          self.manager.upcoming_reminders(date.today()))
        self.banner.pack_forget()

    def _check_reminder_popups(self):
        """Show a pop-up once per day for each task that is due soon or overdue.

        The tasks already shown today are remembered in settings.json.
        """
        today = date.today()
        today_key = today.isoformat()
        settings = storage.load_settings()
        reminded = {key: value for key, value in settings.get("reminded", {}).items()
                    if key.endswith("|" + today_key)}
        new_tasks = [task for task in self.manager.upcoming_reminders(today)
                     if f"{task.task_id}|{today_key}" not in reminded]
        if not new_tasks:
            return
        for task in new_tasks:
            reminded[f"{task.task_id}|{today_key}"] = True
        settings["reminded"] = reminded
        try:
            storage.save_settings(settings)
        except OSError:
            pass  # Worst case, the same reminder appears again next time
        if self.show_reminder_popups:
            lines = "\n".join(t("reminder_line", title=task.title, due=task.due_date)
                              for task in new_tasks[:10])
            messagebox.showinfo(t("reminder_title"), t("reminder_popup", lines=lines),
                                parent=self.root)

    # ----- Export and backup ----------------------------------------------
    def export_tasks(self, file_format):
        """Save all tasks as CSV, Excel or PDF, after asking where to save."""
        tasks = self.manager.show_tasks()  # every task, earliest due date first
        if not tasks:
            messagebox.showinfo(t("title_export"), t("msg_no_tasks_export"), parent=self.root)
            return
        extension, type_name = {"csv": (".csv", "CSV"), "xlsx": (".xlsx", "Excel"),
                                "pdf": (".pdf", "PDF")}[file_format]
        if file_format == "pdf":
            # Warn before saving, so the user can choose CSV or Excel for Arabic text
            if not messagebox.askokcancel(t("title_export"), t("msg_export_pdf_note"),
                                          parent=self.root):
                return
        path = filedialog.asksaveasfilename(
            parent=self.root, title=t("dlg_save_as"), defaultextension=extension,
            initialfile=f"taskmate-{date.today().isoformat()}{extension}",
            filetypes=[(type_name, f"*{extension}"), ("All files", "*.*")])
        if not path:
            return

        headers = [t("col_title"), t("col_subject"), t("col_due"), t("col_priority"),
                   t("col_status"), t("col_completed_on")]
        rows = exporter.task_rows(tasks, status_label, priority_label)
        try:
            if file_format == "csv":
                exporter.export_csv(path, headers, rows)
            elif file_format == "xlsx":
                exporter.export_xlsx(path, t("sheet_name"), headers, rows)
            else:
                exporter.export_pdf(path, f"{t('app_name')} - {t('app_subtitle')}",
                                    date.today().isoformat(), headers, rows,
                                    [260, 140, 90, 80, 90, 100])
        except OSError as error:
            messagebox.showerror(t("title_export"), t("msg_export_failed", error=error),
                                 parent=self.root)
            return
        message = t("msg_export_done", path=path)
        messagebox.showinfo(t("title_export_done"), message, parent=self.root)

    def create_backup_now(self):
        """Save a backup of the current tasks and settings into the backups folder."""
        self.save_tasks()
        try:
            path = backup.create_backup(self.data_path, storage.get_settings_path())
        except BackupError as error:
            messagebox.showerror(t("title_backup"), error_text(error), parent=self.root)
            return
        messagebox.showinfo(t("title_backup"), t("msg_backup_done", path=path), parent=self.root)

    def restore_from_backup(self):
        """Pick a backup file, confirm, then replace the current tasks with its tasks."""
        if not backup.list_backups():
            messagebox.showinfo(t("title_restore"), t("msg_no_backups"), parent=self.root)
            return
        path = filedialog.askopenfilename(
            parent=self.root, title=t("dlg_open_backup"),
            initialdir=backup.get_backup_folder(),
            filetypes=[("TaskMate backup", "*.zip"), ("All files", "*.*")])
        if not path:
            return
        # Show exactly what will happen before replacing anything
        try:
            backup_count = backup.read_backup_task_count(path)
        except BackupError as error:
            messagebox.showerror(t("title_restore"), error_text(error), parent=self.root)
            return
        details = t("msg_restore_detail", current=len(self.manager.tasks), backup=backup_count,
                    file=os.path.basename(path))
        question = t("msg_restore_confirm") + "\n\n" + details
        if not messagebox.askyesno(t("title_restore"), question, parent=self.root):
            return
        try:
            restored, skipped = backup.restore_backup(path, self.data_path,
                                                      storage.get_settings_path())
        except BackupError as error:
            messagebox.showerror(t("title_restore"), error_text(error), parent=self.root)
            return
        # Reload from the restored file and redraw everything with the new data
        loaded_tasks, _notice = storage.load_tasks(self.data_path)
        self.manager = TaskManager(loaded_tasks)
        self.build_ui()
        message = t("msg_restore_done", count=restored)
        if skipped:
            message += "\n" + t("msg_restore_skipped", count=skipped)
        messagebox.showinfo(t("title_restore"), message, parent=self.root)

    def _update_dashboard(self):
        stats = self.manager.get_statistics()
        for key, label in self.stat_labels.items():
            label.config(text=str(stats[key]))

    def _update_action_buttons(self):
        """Change the complete button text to match the selected task."""
        task = self._selected_task_for_buttons()
        if task is not None and task.is_completed():
            self.complete_button.config(text=t("mark_pending"))
        else:
            self.complete_button.config(text=t("mark_complete"))

    def _selected_task_for_buttons(self):
        selection = self.tree.selection()
        return self.manager.find_task(int(selection[0])) if selection else None

    def _update_sort_button_text(self):
        arrow = ARROW_UP if self.sort_ascending else ARROW_DOWN
        self.sort_button_text.set(f"{t('sort_due_date')} {arrow}")

    def _on_status_filter(self, status_keys):
        self.status_filter = status_keys[self.status_box.current()]
        self.show_tasks()

    def _on_priority_filter(self, priority_keys):
        self.priority_filter = priority_keys[self.priority_box.current()]
        self.show_tasks()

    def toggle_sort(self):
        self.sort_ascending = not self.sort_ascending
        self._update_sort_button_text()
        self.show_tasks()

    def clear_filters(self):
        self.status_filter = FILTER_ALL
        self.priority_filter = FILTER_ALL
        self.status_box.current(0)
        self.priority_box.current(0)
        self.search_var.set("")
        self.show_tasks()

    def add_task(self):
        """Open the form to create a new task, then save and refresh."""
        dialog = TaskDialog(self.root, t("dialog_add_title"))
        values = dialog.show()
        if values is None:
            return
        try:
            new_task = self.manager.add_task(**values)
        except TaskValidationError as error:
            messagebox.showerror(t("title_invalid_input"), error_text(error), parent=self.root)
            return
        self.save_tasks()
        self.show_tasks()
        self._select_task(new_task.task_id)

    def edit_task(self):
        """Open the form filled with the selected task, then save the changes."""
        task = self._selected_task()
        if task is None:
            return
        dialog = TaskDialog(self.root, t("dialog_edit_title"), task=task)
        values = dialog.show()
        if values is None:
            return
        try:
            self.manager.edit_task(task.task_id, **values)
        except TaskValidationError as error:
            messagebox.showerror(t("title_invalid_input"), error_text(error), parent=self.root)
            return
        self.save_tasks()
        self.show_tasks()
        self._select_task(task.task_id)

    def delete_task(self):
        """Delete the selected task after the user confirms."""
        task = self._selected_task()
        if task is None:
            return
        confirmed = messagebox.askyesno(
            t("title_delete"), t("msg_delete_confirm", title=task.title), parent=self.root)
        if not confirmed:
            return
        self.manager.delete_task(task.task_id)
        self.save_tasks()
        self.show_tasks()

    def complete_task(self):
        """Toggle the selected task between Completed and Pending."""
        task = self._selected_task()
        if task is None:
            return
        self.manager.complete_task(task.task_id, completed=not task.is_completed())
        self.save_tasks()
        self.show_tasks()

    def _select_task(self, task_id):
        """Highlight a task in the list if it is visible with the current filters."""
        item_id = str(task_id)
        if self.tree.exists(item_id):
            self.tree.selection_set(item_id)
            self.tree.see(item_id)

    def _refresh_overdue(self):
        """Redraw the list and dashboard, then check again in a minute.

        Overdue status depends on today's date, so the list must be refreshed
        even when the user does nothing. New reminders are checked here too.
        """
        self.show_tasks()
        self._check_reminder_popups()
        self._refresh_job = self.root.after(REFRESH_INTERVAL_MS, self._refresh_overdue)

    def on_close(self):
        """Save once more before closing. If saving fails, keep the window open
        so the user does not lose changes."""
        if not self.save_tasks():
            messagebox.showwarning(t("title_save_failed"), t("msg_close_blocked"), parent=self.root)
            return
        if self._refresh_job is not None:
            self.root.after_cancel(self._refresh_job)
        self.root.destroy()


def main():
    root = tk.Tk()
    TaskMateApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
