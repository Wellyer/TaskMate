"""
stats_layout.py - Positions for the statistics charts (no Tkinter here).

The layout returns a list of drawing instructions in window coordinates.
views.py draws them on a Canvas. Keeping the layout pure lets the tests
check for overlapping text at many window sizes, in both languages.

In Arabic (rtl=True) every x position is mirrored, so the reading start is on the right.
"""

BAR_HEIGHT = 22
SUBJECT_ROW = 26
LABEL_WIDTH = 130
WEEK_CHART_HEIGHT = 240    # height of the bars area of the weekly chart
EMPTY_HEIGHT = 300         # height used for the "no tasks yet" message
SCROLL_MARGIN = 20         # space under the last item
MIRROR_ANCHOR = {"nw": "ne", "w": "e", "sw": "se", "ne": "nw", "e": "w", "se": "sw",
                 "n": "n", "s": "s", "center": "center"}


def fit_title(value, max_width):
    """Lines to draw a chart title in max_width: [(text, size), ...].

    Uses size 12 if it fits; otherwise size 10; otherwise two lines at size 10,
    split at the space nearest the middle.
    """
    for size in (12, 10):
        if len(value) * size * 0.65 <= max_width:
            return [(value, size)]
    words = value.split(" ")
    if len(words) < 2:
        return [(value, 10)]
    best = min(range(1, len(words)), key=lambda i: abs(i - len(words) / 2))
    return [(" ".join(words[:best]), 10), (" ".join(words[best:]), 10)]


def _title_height(lines):
    return sum(size * 1.6 for _text, size in lines) + 6


def layout_statistics(width, *, percent, completed, total, streak, subjects, weeks, rtl, texts):
    """Return (drawing_instructions, content_height) for the statistics view.

    content_height is the bottom of the lowest item plus a small margin. The view uses it
    as the scroll area, so scrolling to the bottom always reaches the last item.
    Every subject is drawn, so no data is hidden.

    subjects: list of (name, completed_count, pending_count) in any order.
    weeks: list of (week_start_date, count), oldest first.
    texts: dict with the translated strings (see views.StatisticsView).
    Each instruction is a dict with "kind" ("text", "rect" or "line") and "role",
    which the view maps to a colour.
    """
    ops = []

    def mx(x):
        return width - x if rtl else x

    def anchor(value):
        return MIRROR_ANCHOR[value] if rtl else value

    def text(x, y, value, anchor_value="nw", size=10, bold=False, role="body"):
        ops.append({"kind": "text", "x": mx(x), "y": y, "text": value,
                    "anchor": anchor(anchor_value), "size": size, "bold": bold, "role": role})

    def rect(x1, y1, x2, y2, role):
        ops.append({"kind": "rect", "x1": mx(x1), "y1": y1, "x2": mx(x2), "y2": y2, "role": role})

    def line(x1, y1, x2, y2, role):
        ops.append({"kind": "line", "x1": mx(x1), "y1": y1, "x2": mx(x2), "y2": y2, "role": role})

    if total == 0:
        text(width // 2, EMPTY_HEIGHT // 2, texts["no_data"], anchor_value="center", size=12,
             role="muted")
        return ops, EMPTY_HEIGHT

    left, right = 30, width - 30
    middle = width // 2

    # ----- Progress block (full width) -----
    top = 20
    text(left, top, texts["progress"], size=12, bold=True, role="title")
    bar_top = top + 26
    rect(left, bar_top, right, bar_top + BAR_HEIGHT, "track")
    span = (right - left) * percent / 100
    if span > 0:  # fills from the reading start
        rect(left, bar_top, left + span, bar_top + BAR_HEIGHT, "progress")
    summary_y = bar_top + BAR_HEIGHT + 10
    text(left, summary_y, texts["summary"], size=10, role="muted")
    streak_y = summary_y + 24
    text(left, streak_y, texts["streak"], size=10, bold=True,
         role="success" if streak else "muted")

    # Charts start below the progress block, with a clear gap
    charts_top = streak_y + 40

    # ----- Titles: fit each to its column, and start both charts below the taller title -----
    col_left, col_right = left, middle - 20
    week_left, week_right = middle + 20, right
    subject_lines = fit_title(texts["by_subject"], col_right - col_left)
    week_lines = fit_title(texts["weekly"], week_right - week_left)
    title_height = max(_title_height(subject_lines), _title_height(week_lines))

    def draw_title(x, lines):
        y = charts_top
        for line_text, size in lines:
            text(x, y, line_text, size=size, bold=True, role="title")
            y += size * 1.6

    draw_title(col_left, subject_lines)
    draw_title(week_left, week_lines)

    # ----- Subjects (left column, or right in Arabic) -----
    row_top = charts_top + title_height
    items = sorted(subjects, key=lambda item: -(item[1] + item[2]))
    if items:
        bar_area = max(col_right - col_left - LABEL_WIDTH - 50, 50)
        biggest = max(done + pending for _name, done, pending in items)
        for name, done, pending in items:
            label = name or texts["no_subject"]
            text(col_left, row_top + 9, label[:18], anchor_value="w", size=10, role="body")
            x = col_left + LABEL_WIDTH
            for count, role in ((done, "success"), (pending, "warning")):
                length = bar_area * count / biggest
                if length > 0:
                    rect(x, row_top, x + length, row_top + 18, role)
                    x += length
            text(x + 6, row_top + 9, str(done + pending), anchor_value="w", size=9, role="muted")
            row_top += SUBJECT_ROW
        legend_y = row_top + 6
        rect(col_left, legend_y + 3, col_left + 12, legend_y + 15, "success")
        text(col_left + 18, legend_y + 9, texts["completed"], anchor_value="w", size=9, role="muted")
        rect(col_left + 120, legend_y + 3, col_left + 132, legend_y + 15, "warning")
        text(col_left + 138, legend_y + 9, texts["pending"], anchor_value="w", size=9, role="muted")

    # ----- Weekly completions (right column, or left in Arabic) -----
    chart_top = charts_top + title_height
    baseline = chart_top + WEEK_CHART_HEIGHT
    if weeks:
        biggest = max([count for _start, count in weeks] + [1])
        slot = (week_right - week_left) / len(weeks)
        bar_width = slot * 0.55
        line(week_left, baseline, week_right, baseline, "border")
        for index, (week_start, count) in enumerate(weeks):
            x = week_left + index * slot + (slot - bar_width) / 2
            bar_height = (baseline - chart_top - 20) * count / biggest
            if count:
                rect(x, baseline - bar_height, x + bar_width, baseline, "primary")
                text(x + bar_width / 2, baseline - bar_height - 8, str(count), anchor_value="s",
                     size=9, bold=True, role="body")
            text(x + bar_width / 2, baseline + 12, week_start.strftime("%d/%m"), anchor_value="n",
                 size=8, role="muted")
    return ops, content_bottom(ops) + SCROLL_MARGIN


def content_bottom(ops):
    """The lowest y coordinate of any drawn item (measured, not guessed)."""
    bottoms = [0]
    for op in ops:
        if op["kind"] == "text":
            bottoms.append(text_box(op)[3])
        elif op["kind"] == "rect":
            bottoms.append(max(op["y1"], op["y2"]))
        elif op["kind"] == "line":
            bottoms.append(max(op["y1"], op["y2"]))
    return int(max(bottoms)) + 1


def text_box(op):
    """Approximate bounding box (x1, y1, x2, y2) of a text instruction.

    Character width is estimated at about 0.6 of the font size (0.65 when bold).
    This is an estimate, used only to catch overlaps in tests.
    """
    size = op["size"]
    char_width = size * (0.65 if op["bold"] else 0.6)
    width = len(op["text"]) * char_width
    height = size * 1.6
    x, y = op["x"], op["y"]
    anchor = op["anchor"]
    if anchor in ("nw", "w", "sw"):
        x1 = x
    elif anchor in ("ne", "e", "se"):
        x1 = x - width
    else:  # n, s, center
        x1 = x - width / 2
    if anchor in ("nw", "ne", "n"):
        y1 = y
    elif anchor in ("sw", "se", "s"):
        y1 = y - height
    else:  # w, e, center
        y1 = y - height / 2
    return (x1, y1, x1 + width, y1 + height)
