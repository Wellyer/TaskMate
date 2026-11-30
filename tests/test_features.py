"""
test_features.py - Tests for version 1.2 features that do not need the GUI:
reminders, calendar lookups, progress statistics, export files and backups.

Run from the project folder with:  python -m unittest discover -s tests
"""

import csv
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile
from datetime import date, timedelta

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_FOLDER)

import backup  # noqa: E402
import exporter  # noqa: E402
import storage  # noqa: E402
from backup import BackupError  # noqa: E402
from task_manager import TaskManager, TaskValidationError  # noqa: E402

TODAY = date(2026, 11, 15)  # a Sunday


class ReminderAndCalendarTests(unittest.TestCase):
    def setUp(self):
        self.manager = TaskManager()

    def add(self, title, due, subject="", priority="Medium"):
        return self.manager.add_task(title=title, subject=subject,
                                     due_date=due.isoformat(), priority=priority)

    def test_upcoming_reminders_include_overdue_and_tomorrow_only(self):
        self.add("Overdue", TODAY - timedelta(days=3))
        self.add("Today", TODAY)
        self.add("Tomorrow", TODAY + timedelta(days=1))
        self.add("Later", TODAY + timedelta(days=2))
        done = self.add("Done", TODAY)
        self.manager.complete_task(done.task_id, today=TODAY)
        titles = [task.title for task in self.manager.upcoming_reminders(TODAY)]
        self.assertEqual(titles, ["Overdue", "Today", "Tomorrow"])

    def test_tasks_due_between_is_inclusive_and_hides_completed_by_default(self):
        self.add("Start", TODAY)
        self.add("End", TODAY + timedelta(days=6))
        self.add("Outside", TODAY + timedelta(days=7))
        done = self.add("Finished", TODAY + timedelta(days=2))
        self.manager.complete_task(done.task_id, today=TODAY)
        titles = [t.title for t in self.manager.tasks_due_between(TODAY, TODAY + timedelta(days=6))]
        self.assertEqual(titles, ["Start", "End"])
        with_done = self.manager.tasks_due_between(TODAY, TODAY + timedelta(days=6),
                                                   include_completed=True)
        self.assertEqual(len(with_done), 3)

    def test_subject_summary_counts_each_subject(self):
        self.add("A", TODAY, subject="Maths")
        done = self.add("B", TODAY, subject="Maths")
        self.manager.complete_task(done.task_id, today=TODAY)
        self.add("C", TODAY)
        self.assertEqual(self.manager.subject_summary(), {
            "Maths": {"completed": 1, "pending": 1},
            "": {"completed": 0, "pending": 1},
        })

    def test_completion_percentage_rounds_and_handles_empty_list(self):
        self.assertEqual(self.manager.completion_percentage(), 0)
        first = self.add("A", TODAY)
        self.add("B", TODAY)
        self.add("C", TODAY)
        self.manager.complete_task(first.task_id, today=TODAY)
        self.assertEqual(self.manager.completion_percentage(), 33)


class CompletionDateTests(unittest.TestCase):
    def test_completing_records_date_and_reopening_clears_it(self):
        manager = TaskManager()
        task = manager.add_task(title="Essay", due_date="2026-11-20")
        manager.complete_task(task.task_id, today=TODAY)
        self.assertEqual(task.completed_on, TODAY.isoformat())
        manager.complete_task(task.task_id, completed=False, today=TODAY)
        self.assertEqual(task.completed_on, "")

    def test_completion_date_survives_save_and_load(self):
        manager = TaskManager()
        task = manager.add_task(title="Essay", due_date="2026-11-20")
        manager.complete_task(task.task_id, today=TODAY)
        loaded = TaskManager([type(task).from_dict(task.to_dict())])
        self.assertEqual(loaded.tasks[0].completed_on, TODAY.isoformat())

    def test_bad_completion_date_is_rejected_by_edit(self):
        manager = TaskManager()
        task = manager.add_task(title="Essay", due_date="2026-11-20")
        with self.assertRaises(TaskValidationError):
            manager.edit_task(task.task_id, completed_on="31/12/2026")
        self.assertEqual(task.completed_on, "")


class WeeklyCompletionTests(unittest.TestCase):
    def test_weeks_start_on_sunday_and_cover_requested_range(self):
        manager = TaskManager()
        sunday = TODAY  # 2026-11-15 is a Sunday
        saturday_before = sunday - timedelta(days=1)
        for day in (sunday, saturday_before):
            task = manager.add_task(title=f"T{day}", due_date="2026-12-01")
            manager.complete_task(task.task_id, today=day)
        weeks = manager.weekly_completions(TODAY, weeks=8)
        self.assertEqual(len(weeks), 8)
        self.assertEqual(weeks[-1], (TODAY, 1))          # this week starts Sunday 15 Nov
        self.assertEqual(weeks[-2], (TODAY - timedelta(days=7), 1))  # Saturday 14 Nov
        self.assertTrue(all(start.weekday() == 6 for start, _count in weeks))


class HijriAndStreakTests(unittest.TestCase):
    def test_known_hijri_dates(self):
        # Checked against published dates: 1 Ramadan 1447 and 1 Muharram 1446
        from hijri import gregorian_to_hijri
        self.assertEqual(gregorian_to_hijri(date(2026, 2, 18)), (1447, 9, 1))
        self.assertEqual(gregorian_to_hijri(date(2024, 7, 7)), (1446, 1, 1))

    def test_format_in_both_languages(self):
        from hijri import format_hijri
        self.assertEqual(format_hijri(date(2026, 2, 18), "en"), "1 Ramadan 1447 AH")
        self.assertEqual(format_hijri(date(2026, 2, 18), "ar"), "1 رمضان 1447 هـ")

    def test_streak_counts_consecutive_days_and_allows_today_unfinished(self):
        manager = TaskManager()
        for offset in (0, 1, 2, 4):          # days ending today, yesterday, two days ago, and a gap
            task = manager.add_task(title=f"T{offset}", due_date="2026-12-01")
            manager.complete_task(task.task_id, today=TODAY - timedelta(days=offset))
        self.assertEqual(manager.current_streak(TODAY), 3)
        # Nothing completed today yet: the streak still counts from yesterday
        self.assertEqual(manager.current_streak(TODAY + timedelta(days=1)), 3)
        self.assertEqual(TaskManager().current_streak(TODAY), 0)


class TranslationTests(unittest.TestCase):
    def test_english_and_arabic_have_the_same_keys(self):
        import i18n
        self.assertEqual(set(i18n.TRANSLATIONS["en"]), set(i18n.TRANSLATIONS["ar"]))

    def test_arabic_texts_are_not_empty(self):
        import i18n
        for key, value in i18n.TRANSLATIONS["ar"].items():
            self.assertTrue(value.strip(), key)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="taskmate-export-")
        self.headers = ["Title", "Subject", "Due", "Priority", "Status", "Completed on"]
        self.rows = [
            ["Essay, part 1", "History", "2026-11-20", "High", "Pending", ""],
            ["واجب الرياضيات", "رياضيات", "2026-11-22", "Medium", "Completed", "2026-11-15"],
            ["Quote \"x\" & <y>", "", "2026-11-30", "Low", "Pending", ""],
        ]

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_csv_keeps_arabic_and_commas(self):
        path = os.path.join(self.folder, "t.csv")
        exporter.export_csv(path, self.headers, self.rows)
        with open(path, encoding="utf-8-sig", newline="") as handle:
            data = list(csv.reader(handle))
        self.assertEqual(data[0], self.headers)
        self.assertEqual(data[1][0], "Essay, part 1")
        self.assertEqual(data[2][0], "واجب الرياضيات")

    def test_xlsx_is_a_valid_zip_with_all_rows(self):
        path = os.path.join(self.folder, "t.xlsx")
        exporter.export_xlsx(path, "Tasks", self.headers, self.rows)
        with zipfile.ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertIn("xl/worksheets/sheet1.xml", names)
            sheet = archive.read("xl/worksheets/sheet1.xml").decode("utf-8")
            workbook = archive.read("xl/workbook.xml").decode("utf-8")
        self.assertIn('name="Tasks"', workbook)
        self.assertEqual(sheet.count("<row "), 4)            # header + 3 tasks
        self.assertIn("واجب الرياضيات", sheet)
        self.assertIn("Quote \"x\" &amp; &lt;y&gt;", sheet)

    def test_pdf_has_valid_header_xref_and_all_pages(self):
        path = os.path.join(self.folder, "t.pdf")
        many = [[f"Task {i}", "S", "2026-11-20", "High", "Pending", ""] for i in range(120)]
        exporter.export_pdf(path, "TaskMate", "2026-11-15", self.headers, many,
                            [260, 140, 90, 80, 90, 100])
        with open(path, "rb") as handle:
            data = handle.read()
        self.assertTrue(data.startswith(b"%PDF-1.4"))
        self.assertTrue(data.rstrip().endswith(b"%%EOF"))
        pages = int(re.search(rb"/Count (\d+)", data).group(1))
        self.assertGreaterEqual(pages, 2)  # 120 rows must not fit on one A4 page
        # Each xref entry must point at "N 0 obj"
        startxref = int(re.search(rb"startxref\s+(\d+)", data).group(1))
        xref = data[startxref:startxref + 4]
        self.assertEqual(xref, b"xref")
        entries = re.findall(rb"(\d{10}) (\d{5}) n", data)
        for index, (offset, _gen) in enumerate(entries, start=1):
            self.assertTrue(data[int(offset):].startswith(f"{index} 0 obj".encode()), index)


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="taskmate-backup-")
        self.tasks_path = os.path.join(self.folder, "tasks.json")
        self.settings_path = os.path.join(self.folder, "settings.json")
        self.backups = os.path.join(self.folder, "backups")
        manager = TaskManager()
        manager.add_task(title="Essay", due_date="2026-11-20", subject="History")
        manager.add_task(title="واجب", due_date="2026-11-21")
        storage.save_tasks(manager.tasks, self.tasks_path)
        storage.save_settings({"language": "ar"}, self.settings_path)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_create_then_restore_round_trip(self):
        path = backup.create_backup(self.tasks_path, self.settings_path, folder=self.backups)
        self.assertTrue(os.path.basename(path).startswith("taskmate-backup-"))
        with zipfile.ZipFile(path) as archive:
            self.assertEqual(sorted(archive.namelist()),
                             ["manifest.json", "settings.json", "tasks.json"])
        # Change the data, then restore it
        storage.save_tasks([], self.tasks_path)
        restored, skipped = backup.restore_backup(path, self.tasks_path, self.settings_path,
                                                  folder=self.backups)
        self.assertEqual((restored, skipped), (2, 0))
        loaded, _notice = storage.load_tasks(self.tasks_path)
        self.assertEqual([task.title for task in loaded], ["Essay", "واجب"])
        # Settings (language) are kept, and the replaced data was backed up first
        self.assertEqual(storage.load_settings(self.settings_path)["language"], "ar")
        names = [os.path.basename(p) for p in backup.list_backups(self.backups)]
        self.assertEqual(len(names), 2)
        self.assertTrue(any("before-restore" in name for name in names))

    def test_two_backups_in_the_same_second_do_not_overwrite(self):
        first = backup.create_backup(self.tasks_path, self.settings_path, folder=self.backups)
        second = backup.create_backup(self.tasks_path, self.settings_path, folder=self.backups)
        self.assertNotEqual(first, second)
        self.assertEqual(len(backup.list_backups(self.backups)), 2)

    def test_restore_rejects_non_zip_and_missing_tasks(self):
        bad = os.path.join(self.folder, "taskmate-bad.zip")
        with open(bad, "w", encoding="utf-8") as handle:
            handle.write("not a zip")
        with self.assertRaises(BackupError):
            backup.restore_backup(bad, self.tasks_path, self.settings_path)
        empty = os.path.join(self.folder, "taskmate-empty.zip")
        with zipfile.ZipFile(empty, "w") as archive:
            archive.writestr("readme.txt", "hi")
        with self.assertRaises(BackupError):
            backup.restore_backup(empty, self.tasks_path, self.settings_path)

    def test_read_backup_task_count_does_not_change_data(self):
        path = backup.create_backup(self.tasks_path, self.settings_path, folder=self.backups)
        with open(self.tasks_path, encoding="utf-8") as handle:
            before = handle.read()
        self.assertEqual(backup.read_backup_task_count(path), 2)
        with open(self.tasks_path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), before)
        with self.assertRaises(BackupError):
            backup.read_backup_task_count(os.path.join(self.folder, "missing.zip"))

    def test_restore_skips_invalid_entries_and_reports_count(self):
        content = ('{"version": 1, "tasks": [{"id": 1, "title": "Good", "due_date": "2026-11-20"},'
                   ' {"id": 2, "title": "", "due_date": "2026-11-20"}]}')
        path = os.path.join(self.folder, "taskmate-mixed.zip")
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("tasks.json", content)
        restored, skipped = backup.restore_backup(path, self.tasks_path, self.settings_path,
                                                  folder=self.backups)
        self.assertEqual((restored, skipped), (1, 1))


if __name__ == "__main__":
    unittest.main()
