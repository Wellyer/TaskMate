"""
exporter.py - Export tasks to CSV, Excel (.xlsx) and PDF using only the standard library.

- CSV opens directly in Excel, LibreOffice and Google Sheets. It is saved with a
  byte-order mark so that Arabic text displays correctly in Excel.
- XLSX is a real Excel workbook. It is built by hand from the XML parts that
  the format requires, packed into a ZIP file.
- PDF is written as plain PDF 1.4 with the built-in Helvetica font. That font
  only has Western (Latin) letters, so characters outside Windows-1252
  (for example Arabic letters) are written as '?'. Use CSV or XLSX when the
  data must keep Arabic text.
"""

import csv
import re
import zipfile
from xml.sax.saxutils import escape



# ----- Shared helpers -----------------------------------------------------------

_INVALID_XML_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def task_rows(tasks, status_text, priority_text):
    """Turn tasks into rows of text, using the given functions for display words.

    Columns: title, subject, due date, priority, status, completed on.
    """
    rows = []
    for task in tasks:
        rows.append([
            task.title,
            task.subject or "-",
            task.due_date,
            priority_text(task.priority),
            status_text(task.status),
            task.completed_on or "-",
        ])
    return rows


# ----- CSV ----------------------------------------------------------------------

def export_csv(path, headers, rows):
    """Write a UTF-8 CSV file (with byte-order mark) that Excel opens correctly."""
    with open(path, "w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(headers)
        writer.writerows(rows)


# ----- XLSX (Excel) -------------------------------------------------------------

def _column_letter(index):
    """0 -> A, 1 -> B, ... 26 -> AA."""
    letters = ""
    index += 1
    while index:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def _xml_text(value):
    """Make text safe for an XML document (removes characters XML does not allow)."""
    return escape(_INVALID_XML_CHARS.sub("", str(value)))


def _sheet_xml(headers, rows, widths):
    cols = "".join(
        f'<col min="{index + 1}" max="{index + 1}" width="{width}" customWidth="1"/>'
        for index, width in enumerate(widths)
    )
    all_rows = [headers] + rows
    row_xml = []
    for row_number, values in enumerate(all_rows, start=1):
        style = ' s="1"' if row_number == 1 else ""  # style 1 = bold header
        cells = []
        for column_index, value in enumerate(values):
            reference = f"{_column_letter(column_index)}{row_number}"
            cells.append(
                f'<c r="{reference}" t="inlineStr"{style}>'
                f'<is><t xml:space="preserve">{_xml_text(value)}</t></is></c>'
            )
        row_xml.append(f'<row r="{row_number}">{"".join(cells)}</row>')
    last_reference = f"{_column_letter(len(headers) - 1)}{len(all_rows)}"
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<dimension ref="A1:{last_reference}"/>'
        '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" '
        'activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
        f"<cols>{cols}</cols>"
        f'<sheetData>{"".join(row_xml)}</sheetData>'
        "</worksheet>"
    )


_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/xl/workbook.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
    '<Override PartName="/xl/worksheets/sheet1.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
    '<Override PartName="/xl/styles.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
    "</Types>"
)

_ROOT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="xl/workbook.xml"/>'
    "</Relationships>"
)

_WORKBOOK_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
    'Target="worksheets/sheet1.xml"/>'
    '<Relationship Id="rId2" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
    'Target="styles.xml"/>'
    "</Relationships>"
)

_STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<fonts count="2">'
    '<font><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="11"/><name val="Calibri"/></font>'
    "</fonts>"
    '<fills count="2"><fill><patternFill patternType="none"/></fill>'
    '<fill><patternFill patternType="gray125"/></fill></fills>'
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="2">'
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
    '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
    "</cellXfs>"
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
    "</styleSheet>"
)


def export_xlsx(path, sheet_name, headers, rows):
    """Write an Excel workbook with a bold header row and a frozen top row."""
    # Excel limits sheet names to 31 characters and forbids a few symbols
    safe_name = re.sub(r"[\[\]:*?/\\]", " ", sheet_name).strip()[:31] or "Tasks"
    widths = [40, 22, 14, 12, 14, 16][:len(headers)]
    while len(widths) < len(headers):
        widths.append(16)
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets><sheet name="{_xml_text(safe_name)}" sheetId="1" r:id="rId1"/></sheets>'
        "</workbook>"
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", _CONTENT_TYPES)
        archive.writestr("_rels/.rels", _ROOT_RELS)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", _WORKBOOK_RELS)
        archive.writestr("xl/styles.xml", _STYLES)
        archive.writestr("xl/worksheets/sheet1.xml", _sheet_xml(headers, rows, widths))


# ----- PDF ----------------------------------------------------------------------

PAGE_WIDTH = 842   # A4 landscape, in points (1 point = 1/72 inch)
PAGE_HEIGHT = 595
MARGIN = 36
BODY_SIZE = 8.5
HEADER_SIZE = 9
TITLE_SIZE = 14
ROW_HEIGHT = 15


def _pdf_text(value):
    """Convert text to the bytes a Helvetica PDF font can show, escaping PDF symbols."""
    data = str(value).replace("\r", " ").replace("\n", " ").encode("cp1252", errors="replace")
    text = data.decode("cp1252")
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _fit_text(value, width, size):
    """Shorten text with '...' so it fits roughly inside the column width."""
    max_chars = max(3, int(width / (size * 0.5)))
    text = str(value)
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3] + "..."


def _page_content(lines, columns):
    """Build the drawing commands for one page of the table."""
    commands = []
    for line in lines:
        if line["kind"] == "text":
            commands.append(
                f"BT /{line['font']} {line['size']} Tf 1 0 0 1 {line['x']} {line['y']} Tm "
                f"({_pdf_text(line['text'])}) Tj ET"
            )
        elif line["kind"] == "rect":
            commands.append(
                f"{line['r']} {line['g']} {line['b']} rg "
                f"{line['x']} {line['y']} {line['w']} {line['h']} re f"
            )
        elif line["kind"] == "rule":
            commands.append(
                f"0.78 G 0.5 w {line['x1']} {line['y1']} m {line['x2']} {line['y2']} l S"
            )
    return "\n".join(commands)


def export_pdf(path, title, subtitle, headers, rows, column_widths):
    """Write the tasks as a PDF table. Adds pages automatically."""
    total_width = sum(column_widths)
    table_width = min(total_width, PAGE_WIDTH - 2 * MARGIN)
    scale = table_width / total_width
    widths = [width * scale for width in column_widths]

    # Lay out the page content as drawing operations
    pages = []
    lines = []
    top = PAGE_HEIGHT - MARGIN

    def start_page(first):
        nonlocal lines, top
        lines = []
        top = PAGE_HEIGHT - MARGIN
        if first:
            lines.append({"kind": "text", "font": "F2", "size": TITLE_SIZE, "x": MARGIN,
                          "y": top - TITLE_SIZE, "text": title})
            lines.append({"kind": "text", "font": "F1", "size": BODY_SIZE, "x": MARGIN,
                          "y": top - TITLE_SIZE - 14, "text": subtitle})
            top -= TITLE_SIZE + 30
        draw_header()

    def draw_header():
        nonlocal top
        lines.append({"kind": "rect", "r": 0.90, "g": 0.95, "b": 1.0, "x": MARGIN,
                      "y": top - ROW_HEIGHT + 3, "w": table_width, "h": ROW_HEIGHT})
        x = MARGIN
        for header, width in zip(headers, widths):
            lines.append({"kind": "text", "font": "F2", "size": HEADER_SIZE, "x": x + 4,
                          "y": top - 11, "text": _fit_text(header, width - 8, HEADER_SIZE)})
            x += width
        top -= ROW_HEIGHT

    start_page(first=True)
    for row in rows:
        if top - ROW_HEIGHT < MARGIN:
            pages.append(lines)
            start_page(first=False)
        x = MARGIN
        for value, width in zip(row, widths):
            lines.append({"kind": "text", "font": "F1", "size": BODY_SIZE, "x": x + 4,
                          "y": top - 11, "text": _fit_text(value, width - 8, BODY_SIZE)})
            x += width
        lines.append({"kind": "rule", "x1": MARGIN, "y1": top - ROW_HEIGHT + 3,
                      "x2": MARGIN + table_width, "y2": top - ROW_HEIGHT + 3})
        top -= ROW_HEIGHT
    pages.append(lines)

    _write_pdf(path, pages, columns=widths)


def _write_pdf(path, pages, columns):
    """Assemble the PDF objects, the cross-reference table and the trailer."""
    objects = []  # each entry is the body of one object (bytes)

    def add(body):
        objects.append(body)
        return len(objects)  # object number

    catalog = add(b"")          # 1: placeholder, filled in below
    pages_root = add(b"")       # 2
    font_regular = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    font_bold = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")

    page_numbers = []
    for lines in pages:
        content = _page_content(lines, columns).encode("cp1252", errors="replace")
        content_number = add(
            b"<< /Length " + str(len(content)).encode("ascii") + b" >>\nstream\n" + content + b"\nendstream"
        )
        page_number = add(
            (
                f"<< /Type /Page /Parent {pages_root} 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
                f"/Resources << /Font << /F1 {font_regular} 0 R /F2 {font_bold} 0 R >> >> "
                f"/Contents {content_number} 0 R >>"
            ).encode("ascii")
        )
        page_numbers.append(page_number)

    objects[catalog - 1] = f"<< /Type /Catalog /Pages {pages_root} 0 R >>".encode("ascii")
    kids = " ".join(f"{number} 0 R" for number in page_numbers)
    objects[pages_root - 1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_numbers)} >>".encode("ascii")

    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output))
        output += f"{number} 0 obj\n".encode("ascii") + body + b"\nendobj\n"

    xref_position = len(output)
    output += f"xref\n0 {len(objects) + 1}\n".encode("ascii")
    output += b"0000000000 65535 f \n"
    for offset in offsets:
        output += f"{offset:010d} 00000 n \n".encode("ascii")
    output += (
        f"trailer\n<< /Size {len(objects) + 1} /Root {catalog} 0 R >>\n"
        f"startxref\n{xref_position}\n%%EOF\n"
    ).encode("ascii")

    with open(path, "wb") as pdf_file:
        pdf_file.write(bytes(output))
