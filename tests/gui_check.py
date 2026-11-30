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

        # Small and large windows, to check the statistics layout
        root.geometry("940x600")
        app.notebook.select(app.stats_view)
        root.update()
        screenshot(root, "11-statistics-arabic-small-window")
        # The chart is taller than this window, so the view must scroll to reach the bottom
        canvas = app.stats_view.canvas
        first, last = canvas.yview()
        if last - first < 1.0:
            canvas.yview_moveto(1.0)
            root.update()
            moved_first, _moved_last = canvas.yview()
            assert moved_first > first, "statistics view did not scroll to the bottom"
            screenshot(root, "11b-statistics-arabic-small-window-scrolled-bottom")
            print("statistics at 940x600: scrolled to the bottom and back")
            canvas.yview_moveto(0.0)
            root.update()
        else:
            print("statistics at 940x600 fit without scrolling")
        root.geometry("1400x900")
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
