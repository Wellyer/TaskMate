# TaskMate – Student Task Manager

**English** · [العربية](README.ar.md)

<p align="center">
  <b>A simple, clean desktop app for organising homework, assignments, exams and daily tasks.</b><br>
  English and Arabic interface · Pure Python standard library · Works offline · Windows-friendly
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.9%2B-1565C0">
  <img alt="GUI" src="https://img.shields.io/badge/GUI-Tkinter-1565C0">
  <img alt="Storage" src="https://img.shields.io/badge/Storage-JSON-1565C0">
  <img alt="Dependencies" src="https://img.shields.io/badge/dependencies-none-2E7D32">
  <img alt="Tests" src="https://img.shields.io/badge/tests-40%20unittest-2E7D32">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-1565C0">
  <a href="https://github.com/Wellyer/TaskMate/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/Wellyer/TaskMate/actions/workflows/ci.yml/badge.svg"></a>
</p>

---

## Table of Contents

- [About](#about)
- [Features](#features)
- [Screens at a Glance](#screens-at-a-glance)
- [Quick Start (Windows)](#quick-start-windows)
- [Installation](#installation)
- [Running TaskMate](#running-taskmate)
- [Using TaskMate](#using-taskmate)
- [Keyboard Shortcuts](#keyboard-shortcuts)
- [Changing the Language](#changing-the-language)
- [Data Storage and Backups](#data-storage-and-backups)
- [Project Structure](#project-structure)
- [How the Code Is Organised](#how-the-code-is-organised)
- [Running the Tests](#running-the-tests)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Technologies Used](#technologies-used)
- [Translations and International Use](#translations-and-international-use)
- [Continuous Integration](#continuous-integration)
- [Contributing](#contributing)
- [Changelog](#changelog)
- [License](#license)
- [Arabic Summary (ملخص بالعربية)](#arabic-summary-ملخص-بالعربية)

---

## About

TaskMate helps students stay on top of their work. Add each homework, assignment,
exam or daily task with its subject, due date, priority and description. The
dashboard shows how many tasks are pending, completed or overdue, and you can
search, filter and sort the list in a few clicks.

TaskMate is built as a school project, so the code is kept small and readable:

- **No installation of packages** – only Python's standard library is used.
- **No internet, no database server, no paid API.** Everything is stored in a local JSON file.
- **Every change is saved immediately**, so closing the window never loses work.

## Features

| Area | What you can do |
|---|---|
| **Task management** | Add, edit, delete, and mark tasks as completed (or reopen them as pending). |
| **Task details** | Title, description, subject, due date (`YYYY-MM-DD`), priority (Low / Medium / High), status (Pending / Completed). |
| **Dashboard** | Live counters for **Total**, **Pending**, **Completed** and **Overdue** tasks. |
| **Search** | Find tasks by title or subject (case-insensitive, updates as you type). |
| **Filters** | Filter by status and by priority. **Clear Filters** resets everything. |
| **Sorting** | Sort by due date, ascending or descending. Ties are broken by priority (High first). |
| **Colour cues** | Overdue tasks are shown in **red**; completed tasks are shown in **grey**. |
| **Validation** | Empty titles, invalid or impossible dates, and over-long fields are rejected with a clear message. |
| **Confirmation** | Deleting a task asks for confirmation first. |
| **Languages** | Full **English** and **Arabic (العربية)** interface, with right-to-left layout for Arabic. |
| **Automatic saving** | Every add, edit, delete and status change is written to `tasks.json` at once. |
| **Tabs** | **Tasks** (list and editing), **Calendar** (monthly and weekly views), and **Statistics** (progress charts). |
| **Reminders** | A banner lists tasks that are due today, tomorrow or overdue. A pop-up appears once per day for each of them. |
| **Calendar** | Monthly grid with a count per day, a weekly list (weeks start on Sunday), and a list for the selected day. |
| **Statistics** | Overall progress bar, bars per subject, and completed tasks per week for the last 8 weeks. |
| **Export** | Save all tasks as **CSV**, **Excel (.xlsx)** or **PDF** from the *Tools* menu. |
| **Backup and restore** | *Tools → Backup* creates a ZIP file in the `backups` folder. *Tools → Restore* replaces your tasks from a chosen backup (the current data is backed up first). |
| **Safe data handling** | Missing files start an empty list; damaged files are backed up instead of crashing the app. |

## Screens at a Glance

The main window is laid out as follows:

```
┌──────────────────────────────────────────────────────────────────────────┐
│ TaskMate | Student Task Manager                  2026-12-01 [English ▼] │  ← header (blue)
├──────────────────────────────────────────────────────────────────────────┤
│ [ TOTAL TASKS ]  [ PENDING ]  [ COMPLETED ]  [ OVERDUE ]                 │  ← dashboard
├──────────────────────────────────────────────────────────────────────────┤
│ Search [________]  Status [All ▼]  Priority [All ▼]  [Due Date ▲] [Clear] │  ← toolbar
├──────────────────────────────────────────────────────────────────────────┤
│ Title              Subject    Due Date       Priority   Status          │  ← task table
│ Essay draft        English    Fri, 04 Dec    High       Pending         │
│ Maths worksheet    Maths      Mon, 07 Dec    Medium     Pending         │
├──────────────────────────────────────────────────────────────────────────┤
│ [+ Add Task] [Edit Task] [Mark Complete] [Delete Task]   Changes saved  │  ← actions
└──────────────────────────────────────────────────────────────────────────┘
```

> The table above is a text sketch of the layout. The exact look depends on
> your Windows version and fonts.

## Quick Start (Windows)

1. Install **Python 3.9 or newer** from <https://www.python.org/downloads/>.
   Tick **"Add python.exe to PATH"** during installation.
2. Download this project (`git clone` or the green **Code → Download ZIP** button).
3. Open the `TaskMate` folder, click the address bar, type `cmd`, and press Enter.
4. Run:
   ```bat
   python main.py
   ```

That's it. No `pip install` is needed.

## Installation

### Requirements

| Requirement | Version / Notes |
|---|---|
| Python | **3.9 or newer** (3.11 and 3.12 work well) |
| Tkinter | Included with the official Windows installer ("tcl/tk and IDLE" option, ticked by default) |
| Operating system | Windows 10 or 11 is the target. The code also runs on other systems that have Tkinter. |

### Option A – Clone with Git

```bat
git clone https://github.com/Wellyer/TaskMate.git
cd TaskMate
```

### Option B – Download the ZIP

1. On the GitHub page, click **Code → Download ZIP**.
2. Right-click the ZIP file and choose **Extract All…**.
3. Open the extracted `TaskMate` folder.

### Check your setup (optional)

```bat
python --version
python -c "import tkinter; print('Tkinter OK')"
```

If the second command prints `Tkinter OK`, you are ready.

## Running TaskMate

From the `TaskMate` folder:

```bat
python main.py
```

If `python` is not recognised, try the Windows launcher:

```bat
py main.py
```

The app loads `tasks.json` from the same folder. If the file is missing, TaskMate
starts with an empty list. `settings.json` is created the first time you change the language.

## Using TaskMate

### 1. Add a task

1. Click **+ Add Task**.
2. Fill in the form:

   | Field | Required | Example |
   |---|---|---|
   | Title | **Yes** (cannot be empty, max 100 characters) | `Write history essay` |
   | Subject | No (max 60 characters) | `History` |
   | Due date | **Yes**, format `YYYY-MM-DD` | `2026-12-01` |
   | Priority | Low, Medium (default) or High | `High` |
   | Status | Pending (default) or Completed | `Pending` |
   | Description | No (max 1000 characters; press Enter for a new line) | `Two pages about the Industrial Revolution` |

3. Click **Save Task** (or press **Enter** in a single-line field).

The due date is pre-filled with today's date, so you only need to change it.

### 2. Edit a task

- Select a task and click **Edit Task**, **or**
- double-click a task, **or**
- select it and press **Enter**.

The same form opens filled with the current values. Invalid input keeps the
form open so you can correct it, and nothing changes until the input is valid.

### 3. Mark a task complete (or pending again)

Select a task and click **Mark Complete**. The button changes to **Mark Pending**
for completed tasks; click it again to reopen the task.

### 4. Delete a task

Select a task and click **Delete Task** (or press **Delete**). TaskMate asks for
confirmation first. Deleting cannot be undone.

### 5. Find and organise tasks

- **Search** – type part of a title or subject. The list updates as you type.
  Press **Esc** in the search box to clear it.
- **Status** – show *All*, *Pending* or *Completed* tasks.
- **Priority** – show *All*, *Low*, *Medium* or *High* tasks.
- **Due Date ▲ / ▼** – click to switch between earliest-first and latest-first.
- **Clear Filters** – reset the status, priority and search filters at once.

Filters combine: for example, *Pending + High + search "maths"* shows only the
pending, high-priority maths tasks.

### 6. Read the dashboard

| Card | Meaning |
|---|---|
| **Total** | Every task you have saved |
| **Pending** | Tasks not yet completed |
| **Completed** | Tasks marked as completed |
| **Overdue** | Pending tasks whose due date is **before today**. Tasks due today are not overdue. |

Status bar (bottom): shows how many tasks are visible out of the total, and the
path of the data file.

## Keyboard Shortcuts

| Key | Where | Action |
|---|---|---|
| **Enter** | Task list | Edit the selected task |
| **Double-click** | Task list | Edit the selected task |
| **Delete** | Task list | Delete the selected task (after confirmation) |
| **Enter** | Add / Edit form (single-line fields) | Save the task |
| **Esc** | Add / Edit form | Cancel |
| **Esc** | Search box | Clear the search text |

## Changing the Language

Use the **Language** drop-down at the top right of the window to choose
**English** or **العربية**.

- The whole window is redrawn immediately.
- In Arabic the layout is mirrored (right-to-left): labels, buttons, the table columns and the status bar all follow the Arabic reading direction.
- Your choice is saved in `settings.json` and used the next time you start TaskMate.
- Switching language **never changes your tasks**. Task data is always stored in English
  keys (for example `"priority": "High"`), and only the displayed text is translated.

Translations live in `i18n.py`. To add another language, copy the `"en"` block,
translate each value, and add the language code to `LANGUAGES`.

## Data Storage and Backups

### Files

| File | Purpose | Created by |
|---|---|---|
| `tasks.json` | All your tasks | Shipped with the project; updated by the app |
| `settings.json` | Chosen interface language and reminder history | Created when you change the language or a reminder is shown |
| `backups/taskmate-*.zip` | Backups made from *Tools → Backup* (tasks and settings) | Created by the app; folder is ignored by Git |
| `tasks.corrupt-<date-time>.json` | Backup of a damaged `tasks.json` | Created only if the file cannot be read |
| `tasks.invalid-backup-<date-time>.json` | Copy of `tasks.json` before invalid entries are dropped | Created only if some entries are invalid |

All files are stored in the same folder as `main.py`.

### Format of `tasks.json`

```json
{
    "version": 1,
    "tasks": [
        {
            "id": 1,
            "title": "Write history essay",
            "description": "Two pages about the Industrial Revolution",
            "subject": "History",
            "due_date": "2026-12-01",
            "priority": "High",
            "status": "Pending"
        }
    ]
}
```

### How saving works

- Every change is saved right away. Each save writes to a temporary file first and
  then replaces `tasks.json`, so a crash during saving cannot leave a half-written file.
- The window also saves once more when you close it.

### What happens when a file is damaged

| Problem | What TaskMate does |
|---|---|
| `tasks.json` is missing | Starts with an empty list (normal on a first run). |
| `tasks.json` is empty | Starts with an empty list. |
| `tasks.json` is not valid JSON, or has the wrong structure | Renames it to `tasks.corrupt-<date-time>.json`, shows a warning, and starts with an empty list. |
| Some tasks are invalid (e.g. empty title, bad date) | Loads the valid tasks, copies the original file to `tasks.invalid-backup-<date-time>.json`, and shows a warning listing how many were skipped. |
| The file cannot be read or written | Shows a clear message; the app keeps running. |

### Backing up your tasks

Copy `tasks.json` to a safe place (for example, a USB drive or cloud folder).
To restore, close TaskMate and copy the file back into the project folder.

## Project Structure

```
TaskMate/
├── main.py              # Entry point and the Tkinter window (layout, events, dialogs)
├── task_manager.py      # Task model, validation, add/edit/delete/complete, filter/search/sort, statistics
├── storage.py           # Safe loading and saving of tasks.json and settings.json, backups
├── i18n.py              # English and Arabic text, language switching
├── tests/
│   └── test_taskmate.py # 40 unit tests (logic, storage, translations, regressions)
├── README.ar.md         # Full guide in Arabic
├── .github/
│   ├── workflows/ci.yml # Automated tests and window start-up check
│   ├── ISSUE_TEMPLATE/  # Bug, feature and translation forms
│   └── pull_request_template.md
├── tasks.json           # Task data file (starts empty)
├── CHANGELOG.md         # Release history
├── CONTRIBUTING.md      # How to contribute and add translations
├── LICENSE              # MIT License
├── .gitignore           # Files Git should ignore (cache, temp, backups, settings)
└── README.md            # This file
```

## How the Code Is Organised

TaskMate separates the **interface** from the **logic** and the **storage**:

```
   main.py  (Tkinter window – what you see and click)
      │
      ├──► task_manager.py  (rules: validation, add/edit/delete, filter, sort, statistics)
      │
      ├──► storage.py       (read and write JSON files, backups)
      │
      └──► i18n.py          (all visible text in English and Arabic)
```

Key pieces of code:

| Function / class | File | Role |
|---|---|---|
| `Task` | `task_manager.py` | One task (a dataclass), with `to_dict()` / `from_dict()` for JSON |
| `validate_task_fields()` | `task_manager.py` | Checks and cleans all fields; raises `TaskValidationError` |
| `TaskManager.add_task()` | `task_manager.py` | Validates and adds a task with a new unique id |
| `TaskManager.edit_task()` | `task_manager.py` | Validates **before** changing anything |
| `TaskManager.delete_task()` | `task_manager.py` | Removes a task |
| `TaskManager.complete_task()` | `task_manager.py` | Sets a task to Completed or Pending |
| `TaskManager.show_tasks()` | `task_manager.py` | Returns the filtered, searched and sorted list |
| `TaskManager.get_statistics()` | `task_manager.py` | Totals for the dashboard |
| `load_tasks()` / `save_tasks()` | `storage.py` | Read and write `tasks.json` safely |
| `load_language()` / `save_language()` | `storage.py` | Read and write `settings.json` |
| `TaskDialog` | `main.py` | The Add / Edit form |
| `TaskMateApp` | `main.py` | The main window and its actions |
| `t()` / `set_language()` | `i18n.py` | Look up text in the current language |

The code uses `TaskValidationError`, which carries a translation key rather
than English text, so error messages are shown in the language the user chose.

## Running the Tests

The tests check the logic, file storage and translations. They do **not** open a
window, so they run anywhere Python runs:

```bat
python -m unittest discover -s tests -v
```

Expected result: `Ran 40 tests ... OK`.

What the tests cover:

- Adding, editing, deleting and completing tasks
- Rejecting empty titles, invalid dates, bad priorities or statuses, and over-long text
- Editing with an invalid value leaves the task unchanged
- Filtering by status and priority, searching by title or subject, sorting by due date
- Overdue logic (a task due today is not overdue)
- Saving and loading `tasks.json`, including Arabic text
- Missing, empty, corrupted and partly invalid data files
- Language settings and translation coverage (every error key exists in both languages)

## Troubleshooting

| Problem | Solution |
|---|---|
| `'python' is not recognized as an internal or external command` | Reinstall Python and tick **Add python.exe to PATH**, or run `py main.py`. |
| `ModuleNotFoundError: No module named 'tkinter'` | Reinstall Python from python.org and keep **tcl/tk and IDLE** ticked. |
| The window opens but is blank or very small | Resize the window; the minimum size is 940 × 600. |
| "Invalid due date" when saving | Use the exact format `YYYY-MM-DD`, for example `2026-12-31`, and a real date. |
| Arabic text looks wrong | Make sure Windows has an Arabic-capable font (Segoe UI or Arial include Arabic on most Windows versions). |
| A warning about damaged data appears at startup | Read the message: it names the backup file. Your valid tasks are still loaded. |
| I changed my mind about a deletion | Deletion is permanent. Restore from a backup copy of `tasks.json` if you have one. |
| Tasks disappeared | Check that you are running `main.py` from the project folder; the data file is always next to `main.py`. |

## Limitations

- Single user, single computer: there is no sync, login or sharing.
- No reminders or notifications.
- No task description preview in the list; open the task (Edit) to read it.
- Dates use the `YYYY-MM-DD` format only; there is no calendar picker.
- The interface has two languages (English and Arabic).

## Technologies Used

- **Python 3** – application language (standard library only)
- **Tkinter / ttk** – desktop GUI
- **json** – local data storage
- **tempfile, os, shutil** – safe saving and backups
- **dataclasses, datetime, collections** – data model and dates
- **unittest** – automated tests

No third-party packages, no database, no network access.

## Translations and International Use

- The interface is available in **English** and **Arabic**. Arabic uses a right-to-left layout.
- Dates use the international **ISO format** (`YYYY-MM-DD`), so they are unambiguous in every country.
- All visible text is kept in one file, `i18n.py`, so adding a language does not touch the rest of the code.
- Stored data uses fixed English keys, so a file created in one language opens correctly in any other.
- The code and documentation are in English so that contributors around the world can read them.

**Want to add your language?** Follow the steps in [CONTRIBUTING.md](CONTRIBUTING.md#adding-or-improving-a-translation), or open a *Translation* issue.

## Continuous Integration

Every push to `main` and every pull request runs the workflow in
[`.github/workflows/ci.yml`](.github/workflows/ci.yml):

| Job | Runs on | What it checks |
|---|---|---|
| Unit tests | Windows (Python 3.9, 3.12) and Linux (Python 3.10, 3.12) | All 40 tests pass |
| Window start-up | Windows, Python 3.12 | The real Tkinter window opens and rebuilds in English and Arabic |

Check the latest result on the [Actions page](https://github.com/Wellyer/TaskMate/actions).

## Contributing

Bug reports, feature ideas, code, documentation and translations are all welcome.
Read [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup, project rules
and pull request checklist.

## Changelog

Release history is in [CHANGELOG.md](CHANGELOG.md).

## License

TaskMate is released under the [MIT License](LICENSE). You may use, copy, change
and share it, including for school and commercial projects, as long as the
license notice is kept.

---

## Arabic Summary (ملخص بالعربية)

> **الشرح الكامل بالعربية:** [README.ar.md](README.ar.md)، يشرح المشروع والتثبيت والاستخدام والملفات والكود وحل المشاكل.

**TaskMate** تطبيق سطح مكتب بسيط لتنظيم الواجبات والمشاريع والاختبارات والمهام اليومية.
مكتوب بلغة Python باستخدام مكتبة Tkinter فقط، ويحفظ البيانات في ملف JSON محلي، بدون إنترنت أو قاعدة بيانات.

### أهم المميزات
- إضافة المهام وتعديلها وحذفها وتحديدها كمكتملة.
- لكل مهمة: العنوان، الوصف، المادة، تاريخ التسليم، الأولوية (منخفضة / متوسطة / عالية)، والحالة.
- لوحة إحصائيات: إجمالي المهام، قيد التنفيذ، المكتملة، والمتأخرة.
- بحث بالعنوان أو المادة، وفلترة حسب الحالة والأولوية، وترتيب حسب تاريخ التسليم.
- واجهة **عربية وإنجليزية** مع اتجاه من اليمين لليسار للعربية، وتُحفظ اختيار اللغة.
- حفظ تلقائي بعد كل تغيير، ونسخ احتياطية تلقائية عند تلف الملف.

### طريقة التشغيل على ويندوز
1. ثبّت Python 3.9 أو أحدث من <https://www.python.org/downloads/> مع تفعيل خيار **Add python.exe to PATH**.
2. افتح مجلد `TaskMate` ثم اكتب `cmd` في شريط العنوان واضغط Enter.
3. شغّل الأمر:
   ```bat
   python main.py
   ```

### تغيير اللغة
من القائمة المنسدلة **Language** أعلى يمين النافذة اختر **العربية**.

### تشغيل الاختبارات
```bat
python -m unittest discover -s tests -v
```

### ملاحظة
الاختبارات تغطي المنطق والحفظ والترجمة، لكن نافذة Tkinter نفسها لم تُختبر بعد على شاشة حقيقية.
إذا وجدت مشكلة في النصوص العربية أو المحاذاة، فالرجاء فتح Issue في GitHub.

---

<sub>TaskMate is a student project released for learning purposes.</sub>
