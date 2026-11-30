# Changelog

All notable changes to TaskMate are listed here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).


## [Unreleased]

## [1.1.0] - 2026-11-15

### Added
- Continuous integration on GitHub Actions: unit tests on Windows and Linux
  (Windows: Python 3.9 and 3.12; Linux: Python 3.10 and 3.12) and a start-up check of the Tkinter window in English and Arabic.
- `LICENSE` (MIT), `CONTRIBUTING.md`, this changelog, and issue and pull request templates.
- A complete README with usage guide, data-safety details, troubleshooting and an Arabic summary.
- Full Arabic guide in `README.ar.md`, linked from the English README.
- Project description and topics on GitHub, to help people find the project.

## [1.0.1] - 2026-11-15

### Fixed
- Two damaged-file backups created within the same second could overwrite each other. Each backup now gets a unique name.
- Closing the window when saving failed discarded unsaved changes. TaskMate now stays open and explains why.
- Non-padded dates such as `2026-1-5` were stored as typed and not shown correctly. They are now stored as `2026-01-05`.
- Overdue tasks were not updated while the app stayed open past midnight. The list and dashboard now refresh every minute.
- Priority and status values written in a different letter case (for example `high`) caused valid tasks to be dropped on load. They are now accepted.

### Added
- Full Arabic guide in `README.ar.md`.
- Regression tests for each fix above (40 tests in total).

## [1.0.0] - 2026-11-15

### Added
- Task management: add, edit, delete, and mark tasks as completed or pending.
- Task fields: title, description, subject, due date, priority (Low, Medium, High), status (Pending, Completed).
- Dashboard with total, pending, completed and overdue counts.
- Search by title or subject, filters by status and priority, and sorting by due date.
- English and Arabic interface with right-to-left layout for Arabic; the choice is saved in `settings.json`.
- Automatic saving to `tasks.json`, with safe writes through a temporary file.
- Backups when `tasks.json` is damaged or contains invalid entries.
- 40 unit tests.
