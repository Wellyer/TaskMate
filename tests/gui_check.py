"""
gui_check.py - Opens the real TaskMate window and tries its main features.

It checks, on a real display (CI runs this on Windows):
- the window opens and rebuilds in English and Arabic
- the Calendar and Statistics tabs draw with sample tasks
- CSV, Excel and PDF files can be written
- a backup can be created and restored

It uses temporary files, so your real tasks.json and settings.json are not changed.
Run from the project folder with:  python tests/gui_check.py
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
import tkinter as tk
from datetime import date, timedelta

# Make the project modules importable when this script is started from any folder
PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_FOLDER)

import backup  # noqa: E402
import exporter  # noqa: E402
import i18n  # noqa: E402
import main  # noqa: E402
import storage  # noqa: E402
from task_manager import TaskManager  # noqa: E402


def sample_manager():
    """Some tasks spread over several days, subjects and statuses."""
    today = date.today()
    manager = TaskManager()
    manager.add_task(title="Essay", subject="History", due_date=today.isoformat(), priority="High")
    manager.add_task(title="Maths set", subject="Maths",
                     due_date=(today + timedelta(days=3)).isoformat(), priority="Medium")
    manager.add_task(title="Lab report", subject="Physics",
                     due_date=(today - timedelta(days=2)).isoformat(), priority="Low")
    done = manager.add_task(title="Reading", subject="English",
                            due_date=(today - timedelta(days=1)).isoformat())
    manager.complete_task(done.task_id, today=today - timedelta(days=1))
    return manager


def check_exports(temp_dir, manager):
    tasks = manager.show_tasks()
    headers = ["Title", "Subject", "Due", "Priority", "Status", "Completed on"]
    rows = exporter.task_rows(tasks, lambda status: status, lambda priority: priority)
    exporter.export_csv(os.path.join(temp_dir, "tasks.csv"), headers, rows)
    exporter.export_xlsx(os.path.join(temp_dir, "tasks.xlsx"), "Tasks", headers, rows)
    exporter.export_pdf(os.path.join(temp_dir, "tasks.pdf"), "TaskMate", "check", headers, rows,
                        [260, 140, 90, 80, 90, 100])
    for name in ("tasks.csv", "tasks.xlsx", "tasks.pdf"):
        assert os.path.getsize(os.path.join(temp_dir, name)) > 0, name
    print("export files written (CSV, Excel, PDF)")


SHOT_FOLDER = os.environ.get("TASKMATE_SCREENSHOT_DIR")


def screenshot(widget, name):
    """Save a PNG of a window when TASKMATE_SCREENSHOT_DIR is set (Windows CI only).

    Failures are printed but never fail the check; the screenshot is only for review.
    """
    if not SHOT_FOLDER:
        return
    try:
        os.makedirs(SHOT_FOLDER, exist_ok=True)
        widget.update_idletasks()
        widget.lift()
        for _ in range(10):
            widget.update()
            time.sleep(0.1)
        x, y = widget.winfo_rootx(), widget.winfo_rooty()
        width, height = widget.winfo_width(), widget.winfo_height()
        target = os.path.join(SHOT_FOLDER, name + ".png")
        script = (
            "Add-Type -AssemblyName System.Drawing; "
            f"$b = New-Object System.Drawing.Bitmap {width}, {height}; "
            "$g = [System.Drawing.Graphics]::FromImage($b); "
            f"$g.CopyFromScreen({x}, {y}, 0, 0, $b.Size); "
            f"$b.Save('{target}', [System.Drawing.Imaging.ImageFormat]::Png)"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", script], timeout=60, check=False)
        print(f"screenshot saved: {name}" if os.path.exists(target) else f"screenshot not saved: {name}")
    except Exception as error:  # the screenshot is only a convenience
        print(f"screenshot failed for {name}: {error}")


def open_dropdown(root, box):
    """Open a combobox list so that it appears in the screenshot."""
    root.tk.call("ttk::combobox::Post", str(box))
    root.update()


def close_dropdown(root, box):
    try:
        root.tk.call("ttk::combobox::Unpost", str(box))
    except tk.TclError:
        pass
    root.update()


def check_calendar_navigation(app):
    """Use the real calendar buttons' commands and check the dates they produce."""
    calendar_view = app.calendar_view
    calendar_view.go_to_today()
    start = calendar_view.shown_month
    calendar_view._move(1)
    assert calendar_view.shown_month.month == (start.month % 12) + 1, "next month"
    calendar_view._move(-1)
    assert calendar_view.shown_month == start, "previous month returns"
    calendar_view.set_view("week")
    week_before = calendar_view.selected_day
    calendar_view._move(1)
    assert (calendar_view.selected_day - week_before).days == 7, "next week is seven days later"
    calendar_view._move(-1)
    assert calendar_view.selected_day == week_before, "previous week returns"
    calendar_view.set_view("month")
    calendar_view.go_to_today()
    print("calendar navigation checked: months and weeks move correctly")


def check_statistics_scrolling(root, app, prefix):
    """Scroll the statistics chart through its whole height and check that all of it can be seen.

    This checks what the user sees, not only the scroll position:
    - every drawn item is inside the visible area at some scroll position
    - the lowest item is visible when scrolled to the bottom
    - the scrollbar shows the same position as the chart
    - the mouse wheel scrolls the chart
    """
    canvas = app.stats_view.canvas
    scrollbar = app.stats_view.scrollbar
    app.notebook.select(app.stats_view)
    root.update()
    items = [item for item in canvas.find_all() if canvas.bbox(item)]
    assert items, "statistics chart drew nothing"

    def visible_items():
        top = canvas.canvasy(0)
        bottom_edge = canvas.canvasy(canvas.winfo_height())
        found = []
        for item in items:
            x1, y1, x2, y2 = canvas.bbox(item)
            if y2 >= top and y1 <= bottom_edge:
                found.append(item)
        return found

    seen = set()
    stops = [(0.0, "top"), (0.5, "middle"), (1.0, "bottom")]
    bottom_visible = []
    for position, name in stops:
        canvas.yview_moveto(position)
        root.update()
        first, _last = canvas.yview()
        scroll_first, _scroll_last = scrollbar.get()
        assert abs(scroll_first - first) < 0.01, "scrollbar does not follow the chart"
        visible = visible_items()
        seen.update(visible)
        if name == "bottom":
            bottom_visible = visible
        screenshot(root, f"{prefix}-{name}")
    missing = [canvas.itemcget(item, "text") if canvas.type(item) == "text" else canvas.type(item)
               for item in items if item not in seen]
    assert not missing, f"not visible at any scroll position: {missing[:8]}"
    lowest = max(items, key=lambda item: canvas.bbox(item)[3])
    assert lowest in bottom_visible, "the last item is not visible when scrolled to the bottom"
    assert len(bottom_visible) >= 3, "the bottom of the chart is almost empty"

    canvas.yview_moveto(0.0)
    root.update()
    first, last = canvas.yview()
    if last - first < 1.0:  # only check the wheel when the chart really is taller than the window
        canvas.event_generate("<Enter>")
        root.update()
        canvas.event_generate("<MouseWheel>", delta=-120)
        root.update()
        assert canvas.yview()[0] > 0, "the mouse wheel did not scroll the chart"
        canvas.yview_moveto(0.0)
        root.update()
    print(f"statistics ({prefix}): all {len(items)} items reachable by scrolling; wheel and scrollbar checked")


def main_check():
    temp_dir = tempfile.mkdtemp(prefix="taskmate-check-")
    data_file = os.path.join(temp_dir, "tasks.json")
    settings_file = os.path.join(temp_dir, "settings.json")
    try:
        manager = sample_manager()
        storage.save_tasks(manager.tasks, data_file)
        storage.get_default_data_path = lambda: data_file
        storage.get_settings_path = lambda: settings_file
        backup_folder = os.path.join(temp_dir, "backups")
        backup.get_backup_folder = lambda: backup_folder

        root = tk.Tk()
        app = main.TaskMateApp(root, show_reminder_popups=False)
        root.update()
        app.change_language("ar")          # rebuilds the window in Arabic
        root.update()
        screenshot(root, "01-tasks-arabic")
        app.notebook.select(app.calendar_view)
        root.update()
        screenshot(root, "02-calendar-arabic")
        app.notebook.select(app.stats_view)
        root.update()
        screenshot(root, "03-statistics-arabic")

        # Add and edit dialogs in Arabic (built without waiting, so the screenshot can be taken)
        app.notebook.select(app.tasks_tab)
        root.update()
        add_dialog = main.TaskDialog(root, i18n.t("dialog_add_title"))
        screenshot(add_dialog.window, "05-add-dialog-arabic")
        add_dialog.window.destroy()
        edit_dialog = main.TaskDialog(root, i18n.t("dialog_edit_title"), task=manager.tasks[0])
        screenshot(edit_dialog.window, "06-edit-dialog-arabic")
        edit_dialog.window.destroy()
        open_dropdown(root, app.status_box)
        screenshot(root, "09-dropdown-status-arabic")
        close_dropdown(root, app.status_box)

        # Small window: the chart must scroll, and everything must be reachable
        root.geometry("940x600")
        check_statistics_scrolling(root, app, "11-statistics-arabic-small-window")
        # Large window, to check the full layout
        # Large window, sized to fit the screen (leaves room for the taskbar), so the
        # screenshot is not cut off
        screen_w, screen_h = root.winfo_screenwidth(), root.winfo_screenheight()
        large_w, large_h = min(1400, screen_w - 40), min(900, screen_h - 120)
        print(f"screen {screen_w}x{screen_h}; large window {large_w}x{large_h}")
        root.geometry(f"{large_w}x{large_h}")
        root.update()
        screenshot(root, "12-statistics-arabic-large-window")
        root.geometry("1120x720")

        app.change_language("en")
        root.update()
        screenshot(root, "04-tasks-english")
        app.notebook.select(app.calendar_view)
        root.update()
        screenshot(root, "13-calendar-english")
        app.notebook.select(app.stats_view)
        root.update()
        screenshot(root, "14-statistics-english")
        root.geometry("940x600")
        check_statistics_scrolling(root, app, "15-statistics-english-small-window")
        root.geometry("1120x720")
        app.notebook.select(app.tasks_tab)
        root.update()
        add_dialog = main.TaskDialog(root, i18n.t("dialog_add_title"))
        screenshot(add_dialog.window, "07-add-dialog-english")
        add_dialog.window.destroy()
        edit_dialog = main.TaskDialog(root, i18n.t("dialog_edit_title"), task=manager.tasks[0])
        screenshot(edit_dialog.window, "08-edit-dialog-english")
        edit_dialog.window.destroy()
        open_dropdown(root, app.priority_box)
        screenshot(root, "10-dropdown-priority-english")
        close_dropdown(root, app.priority_box)
        print("window built in English and Arabic; all tabs, dialogs and dropdowns drawn")

        check_calendar_navigation(app)
        check_exports(temp_dir, manager)

        created = backup.create_backup(data_file, settings_file, folder=backup_folder)
        restored, skipped = backup.restore_backup(created, data_file, settings_file)
        assert restored == len(manager.tasks) and skipped == 0, (restored, skipped)
        print("backup created and restored")

        root.destroy()
        print("TaskMate window started and all checks passed.")
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main_check()
