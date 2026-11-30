"""
storage.py - Saves and loads TaskMate data in local JSON files.

tasks.json looks like this:
    {
        "version": 1,
        "tasks": [ {"id": 1, "title": "...", ...}, ... ]
    }

settings.json stores small preferences, for example:
    {"language": "ar", "reminded": {"3|2026-11-15": true}}

Saving is done safely: data is first written to a temporary file and then
moved over the real file, so a crash in the middle of saving cannot wipe
out the existing data.
"""

import json
import os
import shutil
import tempfile
from collections import namedtuple
from datetime import datetime

from i18n import DEFAULT_LANGUAGE, LANGUAGES
from task_manager import Task

DATA_FILE_NAME = "tasks.json"
SETTINGS_FILE_NAME = "settings.json"
DATA_FILE_VERSION = 1

# A message for the user, stored as a translation key plus its parameters.
# The GUI turns it into text with i18n.t(notice.key, **notice.params).
Notice = namedtuple("Notice", ["key", "params"])


def _project_file(file_name):
    """Return the path of a file stored in the same folder as the program."""
    folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder, file_name)


def get_default_data_path():
    """Return the path of tasks.json."""
    return _project_file(DATA_FILE_NAME)


def get_settings_path():
    """Return the path of settings.json."""
    return _project_file(SETTINGS_FILE_NAME)


def _timestamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def _backup_name(file_path, label):
    """Build a unique backup name such as tasks.corrupt-20261115-101500-123456.json.

    Microseconds are included, and a counter is added if the name is still
    taken, so an earlier backup is never overwritten.
    """
    root, extension = os.path.splitext(file_path)
    stamp = _timestamp()
    candidate = f"{root}.{label}-{stamp}{extension}"
    counter = 1
    while os.path.exists(candidate):
        candidate = f"{root}.{label}-{stamp}-{counter}{extension}"
        counter += 1
    return candidate


def _move_corrupted_file(file_path):
    """Rename a damaged data file so the user does not lose it.

    Returns the new path, or None if the rename was not possible.
    """
    backup_path = _backup_name(file_path, "corrupt")
    try:
        os.replace(file_path, backup_path)
        return backup_path
    except OSError:
        return None


def _copy_original_file(file_path):
    """Keep a copy of a file that has some invalid entries. Returns the copy path or None."""
    backup_path = _backup_name(file_path, "invalid-backup")
    try:
        shutil.copy2(file_path, backup_path)
        return backup_path
    except OSError:
        return None


def parse_tasks_text(content):
    """Turn the text of a tasks file into tasks. Never raises for bad content.

    Returns (tasks, problem) where problem is None or a tuple
    (key, params) describing what was wrong. Whole-file problems return no
    tasks; skipped entries are reported with the count of skipped entries.
    """
    if not content.strip():
        return [], None

    try:
        raw_data = json.loads(content)
    except json.JSONDecodeError as error:
        return [], ("warn_invalid_json", {"error": error})

    # Accept the normal {"tasks": [...]} format, or a plain list
    if isinstance(raw_data, dict):
        task_entries = raw_data.get("tasks")
    elif isinstance(raw_data, list):
        task_entries = raw_data
    else:
        task_entries = None
    if not isinstance(task_entries, list):
        return [], ("warn_bad_structure", {})

    tasks = []
    skipped_count = 0
    for entry in task_entries:
        try:
            tasks.append(Task.from_dict(entry))
        except (ValueError, TypeError, KeyError):
            # Skip only the broken entry; keep the rest of the tasks
            skipped_count += 1
    if skipped_count:
        return tasks, ("warn_skipped_tasks", {"count": skipped_count})
    return tasks, None


def load_tasks(file_path=None):
    """Read the tasks from the JSON file.

    Returns a tuple (tasks, notice).
    - tasks is a list of Task objects (empty if there is no usable data).
    - notice is None when everything loaded cleanly, otherwise a Notice
      that the GUI can show to the user.
    The function never raises an exception for missing or broken files.
    """
    file_path = file_path or get_default_data_path()

    # First run: no file yet, so start with an empty list
    if not os.path.exists(file_path):
        return [], None

    try:
        with open(file_path, "r", encoding="utf-8") as data_file:
            content = data_file.read()
    except (OSError, UnicodeDecodeError) as error:
        return [], Notice("warn_open_failed", {"error": error})

    tasks, problem = parse_tasks_text(content)
    if problem is None:
        return tasks, None

    key, params = problem
    if key in ("warn_invalid_json", "warn_bad_structure"):
        # The whole file is unusable: move it aside so it is not overwritten
        return [], _damaged_file_notice(file_path, key, params)

    # Some entries were invalid: keep a copy of the original before the next save drops them
    copy_path = _copy_original_file(file_path) or file_path
    params = dict(params, path=copy_path)
    return tasks, Notice(key, params)


def _damaged_file_notice(file_path, key, params):
    """Move the damaged file aside and build the message that explains it."""
    backup = _move_corrupted_file(file_path)
    params = dict(params)
    params["backup_path"] = backup  # None if the file could not be moved
    return Notice(key, params)


def save_tasks(tasks, file_path=None):
    """Write all tasks to the JSON file.

    Raises OSError if the file cannot be written (the GUI shows this to the user).
    """
    file_path = file_path or get_default_data_path()
    data = {
        "version": DATA_FILE_VERSION,
        "tasks": [task.to_dict() for task in tasks],
    }
    _write_json_atomically(data, file_path)


def load_settings(file_path=None):
    """Return all saved settings as a dictionary (empty if missing or unreadable)."""
    file_path = file_path or get_settings_path()
    try:
        with open(file_path, "r", encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except (OSError, ValueError):
        return {}
    return settings if isinstance(settings, dict) else {}


def save_settings(settings, file_path=None):
    """Write all settings. Raises OSError if the file cannot be written."""
    file_path = file_path or get_settings_path()
    _write_json_atomically(settings, file_path)


def load_language(file_path=None):
    """Return the saved interface language, or the default if none is saved."""
    language = load_settings(file_path).get("language")
    return language if language in LANGUAGES else DEFAULT_LANGUAGE


def save_language(language, file_path=None):
    """Remember the interface language, keeping the other settings.

    Raises OSError if it cannot be written.
    """
    settings = load_settings(file_path)
    settings["language"] = language
    save_settings(settings, file_path)


def _write_json_atomically(data, file_path):
    """Write data as JSON using a temporary file, then replace the real file."""
    folder = os.path.dirname(os.path.abspath(file_path))
    temp_fd, temp_path = tempfile.mkstemp(dir=folder, prefix="tmp-", suffix=".tmp")
    try:
        with os.fdopen(temp_fd, "w", encoding="utf-8") as temp_file:
            json.dump(data, temp_file, indent=4, ensure_ascii=False)
            temp_file.write("\n")
        os.replace(temp_path, file_path)
    except BaseException:
        # Clean up the temporary file if something went wrong
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise
