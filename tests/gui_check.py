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


def screenshot(root, name):
    """Save a PNG of the window when TASKMATE_SCREENSHOT_DIR is set (Windows only).

    Used by CI so the window can be looked at after the run. Failures are
    reported but never fail the check.
    """
    folder = os.environ.get("TASKMATE_SCREENSHOT_DIR")
    if not folder:
        return
    try:
        os.makedirs(folder, exist_ok=True)
        root.lift()
        root.attributes("-topmost", True)
        for _ in range(10):
            root.update()
            time.sleep(0.1)
        x, y = root.winfo_rootx(), root.winfo_rooty()
        width, height = root.winfo_width(), root.winfo_height()
        target = os.path.join(folder, name + ".png")
        script = (
            "Add-Type -AssemblyName System.Drawing; "
            f"$b = New-Object System.Drawing.Bitmap {width}, {height}; "
            "$g = [System.Drawing.Graphics]::FromImage($b); "
            f"$g.CopyFromScreen({x}, {y}, 0, 0, $b.Size); "
            f"$b.Save('{target}', [System.Drawing.Imaging.ImageFormat]::Png)"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", script],
                       timeout=60, check=False)
        root.attributes("-topmost", False)
        print(f"screenshot saved: {target}" if os.path.exists(target)
              else f"screenshot not saved: {name}")
    except Exception as error:  # the screenshot is only a convenience
        print(f"screenshot failed for {name}: {error}")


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
        app.change_language("en")
        root.update()
        screenshot(root, "04-tasks-english")
        print("window built in English and Arabic; calendar and statistics drawn")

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
