"""
test_layout.py - Checks the statistics layout and calendar navigation without a window.

Run from the project folder with:  python -m unittest discover -s tests
"""

import os
import sys
import unittest
from datetime import date, timedelta
from itertools import combinations

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_FOLDER)

import calendar_nav  # noqa: E402
import i18n  # noqa: E402
from stats_layout import content_bottom, layout_statistics, text_box  # noqa: E402

WIDTHS = [500, 640, 800, 940, 1120, 1400]


def texts_for(language):
    i18n.set_language(language)
    return {
        "no_data": i18n.t("stats_no_data"),
        "progress": i18n.t("stats_progress"),
        "summary": i18n.t("stats_summary", done=3, total=10, percent=30),
        "streak": i18n.t("stats_streak", days=12),
        "by_subject": i18n.t("stats_by_subject"),
        "weekly": i18n.t("stats_weekly"),
        "no_subject": i18n.t("stats_no_subject"),
        "completed": i18n.t("status_Completed"),
        "pending": i18n.t("status_Pending"),
    }


def scenarios():
    """Data sets from empty-looking to crowded."""
    long_names = [("A very long subject name for testing", 4, 9), ("", 1, 0),
                  ("Physics", 0, 3), ("مادة طويلة جداً للاختبار", 2, 2)] + \
                 [(f"Subject {i}", i, 10 - i) for i in range(1, 8)]
    base = date(2026, 10, 11)
    weeks_busy = [(base + timedelta(weeks=i), 3 * i) for i in range(8)]
    weeks_empty = [(base + timedelta(weeks=i), 0) for i in range(8)]
    return [
        ("one subject", [("Maths", 1, 0)], weeks_empty, 0, 0),
        ("many subjects", long_names, weeks_busy, 45, 60),
        ("all completed", [("History", 5, 0)], weeks_busy, 100, 0),
    ]


def overlaps(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return min(ax2, bx2) - max(ax1, bx1) > 2 and min(ay2, by2) - max(ay1, by1) > 2


class StatisticsLayoutTests(unittest.TestCase):
    def check(self, language, rtl):
        texts = texts_for(language)
        for name, subjects, weeks, percent, streak in scenarios():
            total = sum(done + pending for _n, done, pending in subjects)
            for width in WIDTHS:
                ops, content_height = layout_statistics(
                    width, percent=percent, completed=round(total * percent / 100), total=total,
                    streak=streak, subjects=subjects, weeks=weeks, rtl=rtl, texts=texts)
                label = f"{language} rtl={rtl} {name} {width}"
                boxes = []
                for op in ops:
                    if op["kind"] != "text":
                        continue
                    box = text_box(op)
                    self.assertGreaterEqual(box[0], -1, f"{label}: {op['text']} starts off-screen")
                    self.assertLessEqual(box[2], width + 1, f"{label}: {op['text']} off the right edge")
                    self.assertLessEqual(box[3], content_height, f"{label}: {op['text']} below the content")
                    boxes.append((box, op["text"]))
                for (box_a, text_a), (box_b, text_b) in combinations(boxes, 2):
                    self.assertFalse(overlaps(box_a, box_b),
                                     f"{label}: '{text_a}' overlaps '{text_b}'")

    def test_every_subject_is_drawn(self):
        texts = texts_for("en")
        subjects = [(f"Subject {i}", i, 1) for i in range(1, 16)]   # more than eight
        ops, _height = layout_statistics(900, percent=10, completed=1, total=10, streak=0,
                                         subjects=subjects, weeks=[], rtl=False, texts=texts)
        labels = [op["text"] for op in ops if op["kind"] == "text" and op["text"].startswith("Subject")]
        self.assertEqual(len(labels), 15)

    def test_content_height_covers_every_item_with_little_space_left(self):
        """The scroll area must end where the drawing ends, not far below it."""
        for language in ("en", "ar"):
            texts = texts_for(language)
            for rtl in (False, True):
                for name, subjects, weeks, percent, streak in scenarios():
                    total = sum(done + pending for _n, done, pending in subjects)
                    for width in WIDTHS:
                        ops, content_height = layout_statistics(
                            width, percent=percent, completed=round(total * percent / 100), total=total,
                            streak=streak, subjects=subjects, weeks=weeks, rtl=rtl, texts=texts)
                        lowest = content_bottom(ops)
                        label = f"{language} rtl={rtl} {name} {width}"
                        self.assertGreaterEqual(content_height, lowest, label)
                        self.assertLessEqual(content_height - lowest, 25, label)

    def test_short_data_gives_a_short_chart(self):
        texts = texts_for("en")
        _ops, short = layout_statistics(900, percent=0, completed=0, total=1, streak=0,
                                        subjects=[("a", 0, 1)], weeks=[], rtl=False, texts=texts)
        _ops, tall = layout_statistics(900, percent=0, completed=0, total=1, streak=0,
                                       subjects=[(f"s{i}", 0, 1) for i in range(40)], weeks=[],
                                       rtl=False, texts=texts)
        self.assertLess(short, 500)
        self.assertGreater(tall, short)

    def test_english_layout_has_no_overlaps(self):
        self.check("en", rtl=False)

    def test_arabic_layout_has_no_overlaps(self):
        self.check("ar", rtl=True)

    def test_arabic_progress_grows_from_the_right(self):
        texts = texts_for("ar")
        ops, _height = layout_statistics(1000, percent=50, completed=1, total=2, streak=0,
                                         subjects=[("x", 1, 1)], weeks=[], rtl=True, texts=texts)
        fills = [op for op in ops if op["kind"] == "rect" and op["role"] == "progress"]
        self.assertEqual(len(fills), 1)
        # Mirrored: the filled part ends at the left of the window and starts further right
        self.assertGreater(fills[0]["x1"], fills[0]["x2"] - 1)  # mirrored corners arrive reversed
        self.assertAlmostEqual(abs(fills[0]["x2"] - fills[0]["x1"]), (1000 - 60) * 0.5, places=3)

    def test_streak_text_is_above_the_charts(self):
        texts = texts_for("ar")
        ops, _height = layout_statistics(1000, percent=10, completed=1, total=10, streak=3,
                                         subjects=[("x", 1, 0)], weeks=[], rtl=True, texts=texts)
        streak_op = next(op for op in ops if op["kind"] == "text" and op["text"] == texts["streak"])
        subject_title = next(op for op in ops if op["kind"] == "text" and op["text"] == texts["by_subject"])
        self.assertLess(text_box(streak_op)[3], text_box(subject_title)[1] - 10)


class CalendarNavigationTests(unittest.TestCase):
    def test_next_and_previous_month(self):
        shown, selected = calendar_nav.shift_month(date(2026, 11, 1), date(2026, 11, 15), 1)
        self.assertEqual((shown, selected), (date(2026, 12, 1), date(2026, 12, 15)))
        shown, selected = calendar_nav.shift_month(date(2026, 11, 1), date(2026, 11, 15), -1)
        self.assertEqual((shown, selected), (date(2026, 10, 1), date(2026, 10, 15)))

    def test_month_end_is_clamped(self):
        _shown, selected = calendar_nav.shift_month(date(2026, 1, 1), date(2026, 1, 31), 1)
        self.assertEqual(selected, date(2026, 2, 28))
        _shown, selected = calendar_nav.shift_month(date(2028, 1, 1), date(2028, 1, 31), 1)
        self.assertEqual(selected, date(2028, 2, 29))  # leap year

    def test_year_boundaries(self):
        self.assertEqual(calendar_nav.shift_month(date(2026, 12, 1), date(2026, 12, 5), 1)[0],
                         date(2027, 1, 1))
        self.assertEqual(calendar_nav.shift_month(date(2026, 1, 1), date(2026, 1, 5), -1)[0],
                         date(2025, 12, 1))
        self.assertEqual(calendar_nav.shift_month(date(2026, 11, 1), date(2026, 11, 1), 14)[0],
                         date(2028, 1, 1))

    def test_next_and_previous_week_cross_months(self):
        shown, selected = calendar_nav.shift_week(date(2026, 11, 30), 1)
        self.assertEqual((shown, selected), (date(2026, 12, 1), date(2026, 12, 7)))
        shown, selected = calendar_nav.shift_week(date(2026, 12, 2), -1)
        self.assertEqual((shown, selected), (date(2026, 11, 1), date(2026, 11, 25)))

    def test_weeks_start_on_sunday(self):
        self.assertEqual(calendar_nav.week_start(date(2026, 11, 15)), date(2026, 11, 15))  # Sunday
        self.assertEqual(calendar_nav.week_start(date(2026, 11, 21)), date(2026, 11, 15))  # Saturday
        self.assertEqual(calendar_nav.week_start(date(2026, 11, 22)), date(2026, 11, 22))  # next Sunday


if __name__ == "__main__":
    unittest.main()
