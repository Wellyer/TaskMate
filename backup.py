"""
backup.py - Create and restore backups of TaskMate data from inside the app.

A backup is a normal ZIP file that contains:
    tasks.json     the tasks
    settings.json  preferences (only when it exists)
    manifest.json  a small description: app name, date and number of tasks

Backups are stored in the 'backups' folder next to main.py. Before every
restore the current data is backed up again, so a restore can be undone.
"""

import json
import os
import tempfile
import zipfile
from datetime import datetime

import storage
from storage import parse_tasks_text, save_tasks

BACKUP_FOLDER_NAME = "backups"
BACKUP_FORMAT_VERSION = 1
TASKS_MEMBER = "tasks.json"
SETTINGS_MEMBER = "settings.json"
MANIFEST_MEMBER = "manifest.json"


class BackupError(Exception):
    """A backup could not be created or restored. The message is a translation key."""

    def __init__(self, key, **params):
        super().__init__(key)
        self.key = key
        self.params = params


def get_backup_folder():
    """Return the backups folder next to main.py, creating it if needed."""
    folder = os.path.join(os.path.dirname(os.path.abspath(storage.__file__)), BACKUP_FOLDER_NAME)
    os.makedirs(folder, exist_ok=True)
    return folder


def _unique_path(folder, base_name):
    """Return folder/base_name.zip, adding a counter if that name is already taken."""
    candidate = os.path.join(folder, f"{base_name}.zip")
    counter = 1
    while os.path.exists(candidate):
        candidate = os.path.join(folder, f"{base_name}-{counter}.zip")
        counter += 1
    return candidate


def create_backup(tasks_path=None, settings_path=None, folder=None, label="backup"):
    """Create a ZIP backup of the tasks and settings. Returns the path of the new file.

    Raises BackupError if the backup cannot be written.
    """
    tasks_path = tasks_path or storage.get_default_data_path()
    settings_path = settings_path or storage.get_settings_path()
    folder = folder or get_backup_folder()
    os.makedirs(folder, exist_ok=True)

    # Read the tasks as they are on disk, so the backup matches the file
    if os.path.exists(tasks_path):
        with open(tasks_path, "r", encoding="utf-8") as tasks_file:
            tasks_text = tasks_file.read()
    else:
        tasks_text = json.dumps({"version": 1, "tasks": []})
    tasks, _problem = parse_tasks_text(tasks_text)

    manifest = {
        "app": "TaskMate",
        "backup_format": BACKUP_FORMAT_VERSION,
        "created": datetime.now().isoformat(timespec="seconds"),
        "task_count": len(tasks),
    }
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    final_path = _unique_path(folder, f"taskmate-{label}-{stamp}")

    # Write to a temporary file first, so a failed backup never leaves a broken ZIP behind
    temp_fd, temp_path = tempfile.mkstemp(dir=folder, prefix="tmp-backup-", suffix=".tmp")
    os.close(temp_fd)
    try:
        with zipfile.ZipFile(temp_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(TASKS_MEMBER, tasks_text)
            if os.path.exists(settings_path):
                with open(settings_path, "r", encoding="utf-8") as settings_file:
                    archive.writestr(SETTINGS_MEMBER, settings_file.read())
            archive.writestr(MANIFEST_MEMBER, json.dumps(manifest, indent=2))
        os.replace(temp_path, final_path)
    except OSError as error:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise BackupError("backup_write_failed", error=error)
    return final_path


def list_backups(folder=None):
    """Return the backup files, newest first."""
    folder = folder or get_backup_folder()
    if not os.path.isdir(folder):
        return []
    names = [name for name in os.listdir(folder)
             if name.startswith("taskmate-") and name.endswith(".zip")]
    return [os.path.join(folder, name) for name in sorted(names, reverse=True)]


def read_backup_task_count(backup_path):
    """Return how many valid tasks a backup holds, without changing any data.

    Used to show the user what a restore will do before it happens.
    Raises BackupError if the file is not a usable TaskMate backup.
    """
    try:
        with zipfile.ZipFile(backup_path) as archive:
            if TASKS_MEMBER not in archive.namelist():
                raise BackupError("backup_missing_tasks")
            tasks_text = archive.read(TASKS_MEMBER).decode("utf-8")
    except (zipfile.BadZipFile, OSError, KeyError, UnicodeDecodeError):
        raise BackupError("backup_bad_file")
    tasks, problem = parse_tasks_text(tasks_text)
    if problem and problem[0] in ("warn_invalid_json", "warn_bad_structure"):
        raise BackupError("backup_bad_data")
    return len(tasks)


def restore_backup(backup_path, tasks_path=None, settings_path=None, folder=None):
    """Replace the current tasks with the tasks in a backup.

    The current data is backed up first (label 'before-restore').
    Settings such as the language are kept as they are.
    Returns (restored_count, skipped_count).
    Raises BackupError if the file is not a usable TaskMate backup.
    """
    tasks_path = tasks_path or storage.get_default_data_path()
    settings_path = settings_path or storage.get_settings_path()

    try:
        with zipfile.ZipFile(backup_path) as archive:
            if TASKS_MEMBER not in archive.namelist():
                raise BackupError("backup_missing_tasks")
            tasks_bytes = archive.read(TASKS_MEMBER)
    except (zipfile.BadZipFile, OSError, KeyError):
        raise BackupError("backup_bad_file")

    try:
        tasks_text = tasks_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise BackupError("backup_bad_data")

    tasks, problem = parse_tasks_text(tasks_text)
    if problem and problem[0] in ("warn_invalid_json", "warn_bad_structure"):
        raise BackupError("backup_bad_data")
    skipped = problem[1]["count"] if problem else 0

    # Keep a copy of what is being replaced, so the user can get it back
    if os.path.exists(tasks_path):
        create_backup(tasks_path, settings_path, folder=folder, label="before-restore")

    try:
        save_tasks(tasks, tasks_path)
    except OSError as error:
        raise BackupError("backup_write_failed", error=error)
    return len(tasks), skipped
