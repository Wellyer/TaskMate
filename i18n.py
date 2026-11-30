"""
i18n.py - English and Arabic text for TaskMate.

Every piece of text shown to the user comes from the TRANSLATIONS table.
Use t("key") to get the text for the current language, and t("key", name=value)
to fill in placeholders such as {title}.

Task data (priorities, statuses) is always stored in English keys such as
"High" or "Pending" in the JSON file, so changing the language never changes
the saved data.
"""

LANGUAGES = {"en": "English", "ar": "العربية"}
DEFAULT_LANGUAGE = "en"

# Languages written right-to-left. Add a code here when adding such a language.
RIGHT_TO_LEFT_LANGUAGES = {"ar"}

TRANSLATIONS = {
    "en": {
        # Window and header
        "app_name": "TaskMate",
        "app_subtitle": "Student Task Manager",
        "language_label": "Language",

        # Dashboard cards
        "stat_total": "TOTAL TASKS",
        "stat_pending": "PENDING",
        "stat_completed": "COMPLETED",
        "stat_overdue": "OVERDUE",

        # Toolbar
        "search": "Search",
        "status": "Status",
        "priority": "Priority",
        "all": "All",
        "clear_filters": "Clear Filters",
        "sort_due_date": "Due Date",

        # Table headings
        "col_title": "Title",
        "col_subject": "Subject",
        "col_due": "Due Date",
        "col_priority": "Priority",
        "col_status": "Status",

        # Priority and status values (shown to the user only)
        "priority_Low": "Low",
        "priority_Medium": "Medium",
        "priority_High": "High",
        "status_Pending": "Pending",
        "status_Completed": "Completed",

        # Action buttons
        "add_task": "+ Add Task",
        "edit_task": "Edit Task",
        "mark_complete": "Mark Complete",
        "mark_pending": "Mark Pending",
        "delete_task": "Delete Task",
        "autosave_note": "Changes are saved automatically.",

        # Add / edit dialog
        "dialog_add_title": "Add New Task",
        "dialog_edit_title": "Edit Task",
        "field_title": "Title *",
        "field_subject": "Subject",
        "field_due": "Due date *",
        "due_hint": "Format: YYYY-MM-DD (example: 2026-12-31)",
        "field_priority": "Priority",
        "field_status": "Status",
        "field_description": "Description",
        "save_task": "Save Task",
        "cancel": "Cancel",

        # Status bar
        "status_bar": "Showing {shown} of {total} task(s).   Data file: {path}",

        # Messages
        "title_no_selection": "No task selected",
        "msg_no_selection": "Please select a task in the list first.",
        "title_invalid_input": "Invalid input",
        "title_save_failed": "Save failed",
        "msg_save_failed": "TaskMate could not save your tasks.\n\n{error}",
        "msg_close_blocked": "Your latest changes could not be saved, so TaskMate will stay open. Fix the problem (for example, close other programs that use tasks.json) and try closing again.",
        "title_delete": "Delete task",
        "msg_delete_confirm": "Delete the task '{title}'?\n\nThis cannot be undone.",
        "title_data_warning": "Data warning",

        # Validation errors
        "err_title_empty": "The task title cannot be empty.",
        "err_title_long": "The title must be {max} characters or fewer.",
        "err_subject_long": "The subject must be {max} characters or fewer.",
        "err_description_long": "The description must be {max} characters or fewer.",
        "err_due_required": "Due date is required (format YYYY-MM-DD).",
        "err_due_invalid": "'{value}' is not a valid due date. Use YYYY-MM-DD, e.g. 2026-12-31.",
        "err_priority": "Priority must be Low, Medium or High.",
        "err_status": "Status must be Pending or Completed.",
        "err_unknown_field": "Unknown task field(s): {fields}",
        "err_task_entry_not_object": "Task entry is not an object.",
        "err_task_id": "Task entry has no valid id.",

        # Data file warnings
        "warn_open_failed": "Could not open the data file ({error}). Starting with an empty list.",
        "warn_invalid_json": "The data file is not valid JSON ({error}). TaskMate started with an empty task list.{backup_note}",
        "warn_bad_structure": "The data file has an unexpected structure. TaskMate started with an empty task list.{backup_note}",
        "warn_backup_note": "\n\nThe damaged file was saved as:\n{path}",
        "warn_skipped_tasks": "{count} saved task(s) were invalid and were not loaded.\n\nA copy of your original file was saved as:\n{path}",

        # ----- Version 1.2: tabs, calendar, statistics, export, backup, reminders -----
        "tab_tasks": "Tasks",
        "tab_calendar": "Calendar",
        "tab_statistics": "Statistics",
        "menu_tools": "Tools",
        "menu_export": "Export",
        "export_csv": "Export to CSV (Excel, Google Sheets)",
        "export_excel": "Export to Excel (.xlsx)",
        "export_pdf": "Export to PDF",
        "menu_backup": "Backup",
        "backup_create": "Create backup now",
        "backup_restore": "Restore from a backup...",
        "title_export": "Export",
        "title_export_done": "Export complete",
        "msg_export_done": "The file was saved as:\n{path}",
        "msg_export_pdf_note": "PDF files show Latin letters only, so Arabic text is replaced with '?'. Use Excel or CSV to keep Arabic text.",
        "msg_no_tasks_export": "There are no tasks to export.",
        "msg_export_failed": "The file could not be saved.\n\n{error}",
        "dlg_save_as": "Save as",
        "sheet_name": "Tasks",
        "col_completed_on": "Completed on",
        "title_backup": "Backup",
        "msg_backup_done": "Backup saved as:\n{path}",
        "title_restore": "Restore backup",
        "dlg_open_backup": "Choose a backup file",
        "msg_restore_confirm": "Replace your current tasks with the tasks from this backup?\n\nYour current tasks will be backed up first.",
        "msg_restore_detail": "Current tasks now: {current}. Tasks in this backup: {backup}. Backup file: {file}",
        "msg_restore_done": "{count} task(s) restored.",
        "msg_restore_skipped": "{count} invalid task(s) were skipped.",
        "msg_no_backups": "No backups were found in the backups folder.",
        "backup_bad_file": "The file is not a TaskMate backup.",
        "backup_missing_tasks": "The backup does not contain any task data.",
        "backup_bad_data": "The tasks in this backup are damaged and cannot be restored.",
        "backup_write_failed": "The data could not be written.\n\n{error}",
        "reminder_banner": "{count} pending task(s) are due within 24 hours or overdue.",
        "reminder_show": "Show tasks",
        "reminder_hide": "Hide",
        "reminder_title": "Upcoming deadlines",
        "reminder_popup": "These tasks are due within 24 hours or are overdue:\n\n{lines}",
        "reminder_line": "{title}: {due}",
        "cal_today": "Today",
        "cal_view_month": "Month",
        "cal_view_week": "Week",
        "cal_day_title": "Tasks due on {date}",
        "cal_day_empty": "No tasks on this day.",
        "cal_week_title": "Tasks this week",
        "stats_progress": "Overall progress",
        "stats_summary": "{done} of {total} tasks completed ({percent}%)",
        "stats_by_subject": "Completed and pending, by subject",
        "stats_weekly": "Tasks completed per week (last 8 weeks)",
        "stats_no_data": "Add tasks to see your progress here.",
        "stats_no_subject": "No subject",
        "stats_streak": "Streak: {days} day(s) in a row with a completed task",
    },
    "ar": {
        # Window and header
        "app_name": "TaskMate",
        "app_subtitle": "مدير المهام الدراسية",
        "language_label": "اللغة",

        # Dashboard cards
        "stat_total": "إجمالي المهام",
        "stat_pending": "قيد التنفيذ",
        "stat_completed": "مكتملة",
        "stat_overdue": "متأخرة",

        # Toolbar
        "search": "بحث",
        "status": "الحالة",
        "priority": "الأولوية",
        "all": "الكل",
        "clear_filters": "مسح الفلاتر",
        "sort_due_date": "تاريخ التسليم",

        # Table headings
        "col_title": "العنوان",
        "col_subject": "المادة",
        "col_due": "تاريخ التسليم",
        "col_priority": "الأولوية",
        "col_status": "الحالة",

        # Priority and status values
        "priority_Low": "منخفضة",
        "priority_Medium": "متوسطة",
        "priority_High": "عالية",
        "status_Pending": "قيد التنفيذ",
        "status_Completed": "مكتملة",

        # Action buttons
        "add_task": "+ إضافة مهمة",
        "edit_task": "تعديل المهمة",
        "mark_complete": "تحديد كمكتملة",
        "mark_pending": "إعادة إلى قيد التنفيذ",
        "delete_task": "حذف المهمة",
        "autosave_note": "يتم حفظ التغييرات تلقائياً.",

        # Add / edit dialog
        "dialog_add_title": "إضافة مهمة جديدة",
        "dialog_edit_title": "تعديل المهمة",
        "field_title": "العنوان *",
        "field_subject": "المادة",
        "field_due": "تاريخ التسليم *",
        "due_hint": "الصيغة: YYYY-MM-DD (مثال: 2026-12-31)",
        "field_priority": "الأولوية",
        "field_status": "الحالة",
        "field_description": "الوصف",
        "save_task": "حفظ المهمة",
        "cancel": "إلغاء",

        # Status bar
        "status_bar": "عرض {shown} من {total} مهمة.   ملف البيانات: {path}",

        # Messages
        "title_no_selection": "لم يتم تحديد مهمة",
        "msg_no_selection": "يرجى تحديد مهمة من القائمة أولاً.",
        "title_invalid_input": "إدخال غير صحيح",
        "title_save_failed": "فشل الحفظ",
        "msg_save_failed": "تعذر على TaskMate حفظ مهامك.\n\n{error}",
        "msg_close_blocked": "تعذر حفظ آخر التغييرات، لذلك ستبقى نافذة TaskMate مفتوحة. عالج المشكلة (مثلاً أغلق البرامج الأخرى التي تستخدم tasks.json) ثم حاول الإغلاق مرة أخرى.",
        "title_delete": "حذف المهمة",
        "msg_delete_confirm": "هل تريد حذف المهمة '{title}'؟\n\nلا يمكن التراجع عن هذا الإجراء.",
        "title_data_warning": "تنبيه البيانات",

        # Validation errors
        "err_title_empty": "لا يمكن أن يكون عنوان المهمة فارغاً.",
        "err_title_long": "يجب ألا يتجاوز العنوان {max} حرفاً.",
        "err_subject_long": "يجب ألا تتجاوز المادة {max} حرفاً.",
        "err_description_long": "يجب ألا يتجاوز الوصف {max} حرفاً.",
        "err_due_required": "تاريخ التسليم مطلوب (الصيغة YYYY-MM-DD).",
        "err_due_invalid": "'{value}' ليس تاريخ تسليم صحيحاً. استخدم الصيغة YYYY-MM-DD، مثل 2026-12-31.",
        "err_priority": "يجب أن تكون الأولوية منخفضة أو متوسطة أو عالية.",
        "err_status": "يجب أن تكون الحالة قيد التنفيذ أو مكتملة.",
        "err_unknown_field": "حقل مهمة غير معروف: {fields}",
        "err_task_entry_not_object": "عنصر المهمة ليس كائناً صالحاً.",
        "err_task_id": "عنصر المهمة لا يحتوي على معرّف صالح.",

        # Data file warnings
        "warn_open_failed": "تعذر فتح ملف البيانات ({error}). سيتم البدء بقائمة فارغة.",
        "warn_invalid_json": "ملف البيانات ليس بصيغة JSON صالحة ({error}). بدأ TaskMate بقائمة مهام فارغة.{backup_note}",
        "warn_bad_structure": "ملف البيانات بتركيب غير متوقع. بدأ TaskMate بقائمة مهام فارغة.{backup_note}",
        "warn_backup_note": "\n\nتم حفظ الملف التالف باسم:\n{path}",
        "warn_skipped_tasks": "{count} من المهام المحفوظة غير صالحة ولم يتم تحميلها.\n\nتم حفظ نسخة من الملف الأصلي في:\n{path}",

        # ----- Version 1.2: tabs, calendar, statistics, export, backup, reminders -----
        "tab_tasks": "المهام",
        "tab_calendar": "التقويم",
        "tab_statistics": "الإحصائيات",
        "menu_tools": "أدوات",
        "menu_export": "تصدير",
        "export_csv": "تصدير إلى CSV (Excel وGoogle Sheets)",
        "export_excel": "تصدير إلى Excel (.xlsx)",
        "export_pdf": "تصدير إلى PDF",
        "menu_backup": "النسخ الاحتياطي",
        "backup_create": "إنشاء نسخة احتياطية الآن",
        "backup_restore": "استعادة من نسخة احتياطية...",
        "title_export": "تصدير",
        "title_export_done": "اكتمل التصدير",
        "msg_export_done": "تم حفظ الملف في:\n{path}",
        "msg_export_pdf_note": "ملفات PDF تعرض الحروف اللاتينية فقط، لذلك يُستبدل النص العربي بعلامة '?'. استخدم Excel أو CSV للاحتفاظ بالنص العربي.",
        "msg_no_tasks_export": "لا توجد مهام لتصديرها.",
        "msg_export_failed": "تعذر حفظ الملف.\n\n{error}",
        "dlg_save_as": "حفظ باسم",
        "sheet_name": "المهام",
        "col_completed_on": "تاريخ الإكمال",
        "title_backup": "نسخ احتياطي",
        "msg_backup_done": "تم حفظ النسخة الاحتياطية في:\n{path}",
        "title_restore": "استعادة نسخة احتياطية",
        "dlg_open_backup": "اختر ملف النسخة الاحتياطية",
        "msg_restore_confirm": "هل تريد استبدال مهامك الحالية بمهام هذه النسخة؟\n\nسيتم حفظ مهامك الحالية في نسخة احتياطية أولاً.",
        "msg_restore_detail": "المهام الحالية: {current}. المهام في هذه النسخة: {backup}. ملف النسخة: {file}",
        "msg_restore_done": "تمت استعادة {count} مهمة.",
        "msg_restore_skipped": "تم تجاهل {count} مهمة غير صالحة.",
        "msg_no_backups": "لم يتم العثور على نسخ احتياطية في مجلد النسخ.",
        "backup_bad_file": "الملف ليس نسخة احتياطية من TaskMate.",
        "backup_missing_tasks": "النسخة الاحتياطية لا تحتوي على بيانات مهام.",
        "backup_bad_data": "المهام في هذه النسخة تالفة ولا يمكن استعادتها.",
        "backup_write_failed": "تعذرت كتابة البيانات.\n\n{error}",
        "reminder_banner": "لديك {count} مهمة قيد التنفيذ مستحقة خلال 24 ساعة أو متأخرة.",
        "reminder_show": "عرض المهام",
        "reminder_hide": "إخفاء",
        "reminder_title": "مواعيد قريبة",
        "reminder_popup": "هذه المهام مستحقة خلال 24 ساعة أو متأخرة:\n\n{lines}",
        "reminder_line": "{title}: {due}",
        "cal_today": "اليوم",
        "cal_view_month": "شهر",
        "cal_view_week": "أسبوع",
        "cal_day_title": "مهام مستحقة في {date}",
        "cal_day_empty": "لا توجد مهام في هذا اليوم.",
        "cal_week_title": "مهام هذا الأسبوع",
        "stats_progress": "التقدم العام",
        "stats_summary": "{done} من {total} مهمة مكتملة ({percent}%)",
        "stats_by_subject": "المكتمل والمتبقي حسب المادة",
        "stats_weekly": "المهام المكتملة كل أسبوع (آخر 8 أسابيع)",
        "stats_no_data": "أضف مهاماً لترى تقدمك هنا.",
        "stats_no_subject": "بدون مادة",
        "stats_streak": "سلسلة الإنجاز: {days} يوم متتالٍ بمهمة مكتملة",
    },
}

MONTH_NAMES = {
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
    "ar": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
           "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
}
# Calendar weeks start on Sunday (common in Saudi Arabia and many other countries)
WEEKDAY_SHORT_NAMES = {
    "en": ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
    "ar": ["أحد", "إثن", "ثلا", "أرب", "خمي", "جمع", "سبت"],
}


def month_name(month_number):
    """Name of a month (1-12) in the current language."""
    return MONTH_NAMES[_current_language][month_number - 1]


def weekday_short_names():
    """Short names of the weekdays in the current language, starting with Sunday."""
    return WEEKDAY_SHORT_NAMES[_current_language]


_current_language = DEFAULT_LANGUAGE


def set_language(code):
    """Choose the language used by t(). Unknown codes are ignored."""
    global _current_language
    if code in LANGUAGES:
        _current_language = code


def get_language():
    return _current_language


def is_rtl():
    """True when the current language is written right-to-left."""
    return _current_language in RIGHT_TO_LEFT_LANGUAGES


def t(key, **params):
    """Return the text for key in the current language, filled with params.

    Falls back to English if a translation is missing, and to the key itself
    if the key does not exist at all.
    """
    table = TRANSLATIONS.get(_current_language, {})
    text = table.get(key) or TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**params) if params else text
