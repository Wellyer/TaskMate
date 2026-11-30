# Changelog

All notable changes to TaskMate are listed here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Continuous integration on GitHub Actions: unit tests on Windows and Linux
  (Windows: Python 3.9 and 3.12; Linux: Python 3.10 and 3.12) and a start-up check of the Tkinter window in English and Arabic.
- `LICENSE` (MIT), `CONTRIBUTING.md`, this changelog, and issue and pull request templates.
- A complete README with usage guide, data-safety details, troubleshooting and an Arabic summary.

## [1.0.0] - 2026-11-15

### Added
- Task management: add, edit, delete, and mark tasks as completed or pending.
- Task fields: title, description, subject, due date, priority (Low, Medium, High), status (Pending, Completed).
- Dashboard with total, pending, completed and overdue counts.
- Search by title or subject, filters by status and priority, and sorting by due date.
- English and Arabic interface with right-to-left layout for Arabic; the choice is saved in `settings.json`.
- Automatic saving to `tasks.json`, with safe writes through a temporary file.
- Backups when `tasks.json` is damaged or contains invalid entries.
- 36 unit tests.
