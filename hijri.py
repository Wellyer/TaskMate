"""
hijri.py - Converts Gregorian dates to the Hijri (Islamic) calendar.

Uses the arithmetic "tabular" Islamic calendar (Kuwaiti algorithm).
It needs no internet and no extra libraries. Its dates can differ by one day
from the official month sighting in Saudi Arabia (Umm al-Qura), so the app
labels them as calculated dates.
"""


HIJRI_MONTH_NAMES = {
    "en": ["Muharram", "Safar", "Rabi al-Awwal", "Rabi al-Thani", "Jumada al-Awwal",
           "Jumada al-Thani", "Rajab", "Sha'ban", "Ramadan", "Shawwal", "Dhu al-Qi'dah",
           "Dhu al-Hijjah"],
    "ar": ["محرم", "صفر", "ربيع الأول", "ربيع الآخر", "جمادى الأولى", "جمادى الآخرة",
           "رجب", "شعبان", "رمضان", "شوال", "ذو القعدة", "ذو الحجة"],
}


def gregorian_to_hijri(day):
    """Return (hijri_year, hijri_month, hijri_day) for a datetime.date."""
    gy, gm, gd = day.year, day.month, day.day
    # Julian day number of the Gregorian date
    jd = ((1461 * (gy + 4800 + (gm - 14) // 12)) // 4
          + (367 * (gm - 2 - 12 * ((gm - 14) // 12))) // 12
          - (3 * ((gy + 4900 + (gm - 14) // 12) // 100)) // 4
          + gd - 32075)
    # Count days from the Islamic epoch, then split into 30-year cycles
    length = jd - 1948440 + 10632
    cycles = (length - 1) // 10631
    length = length - 10631 * cycles + 354
    j = ((10985 - length) // 5316) * ((50 * length) // 17719) + (length // 5670) * ((43 * length) // 15238)
    length = (length - ((30 - j) // 15) * ((17719 * j) // 50)
              - (j // 16) * ((15238 * j) // 43) + 29)
    month = (24 * length) // 709
    hijri_day = length - (709 * month) // 24
    hijri_year = 30 * cycles + j - 30
    return hijri_year, month, hijri_day


def format_hijri(day, language="en"):
    """Readable Hijri date, e.g. '27 Jumada al-Awwal 1448 AH' or '27 جمادى الأولى 1448 هـ'."""
    year, month, hijri_day = gregorian_to_hijri(day)
    name = HIJRI_MONTH_NAMES.get(language, HIJRI_MONTH_NAMES["en"])[month - 1]
    suffix = "هـ" if language == "ar" else "AH"
    return f"{hijri_day} {name} {year} {suffix}"


def hijri_month_label(day, language="en"):
    """Hijri month and year only, e.g. 'Jumada al-Awwal 1448'."""
    year, month, _hijri_day = gregorian_to_hijri(day)
    name = HIJRI_MONTH_NAMES.get(language, HIJRI_MONTH_NAMES["en"])[month - 1]
    return f"{name} {year}"
