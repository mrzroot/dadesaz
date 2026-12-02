"""Exact Jalali (Solar Hijri) <-> Gregorian calendar conversion and Persian formatting."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

PERSIAN_MONTHS = (
    "فروردین",
    "اردیبهشت",
    "خرداد",
    "تیر",
    "مرداد",
    "شهریور",
    "مهر",
    "آبان",
    "آذر",
    "دی",
    "بهمن",
    "اسفند",
)

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def to_persian_digits(text: str) -> str:
    return text.translate(PERSIAN_DIGITS)


def is_jalali_leap(jy: int) -> bool:
    """Standard 33-year cycle approximation accurate for modern dates (1200-1600 SH)."""
    breaks = (-61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635, 2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178)
    bl = len(breaks)
    gy = jy + 621
    leap_j = -14
    jp = breaks[0]
    jump = 0
    for i in range(1, bl):
        jm = breaks[i]
        jump = jm - jp
        if jy < jm:
            break
        leap_j += (jump // 33) * 8 + (jump % 33) // 4
        jp = jm
    n = jy - jp
    if jump - n < 6:
        n = n - jump + ((jump + 4) // 33) * 33
    leap = (((n + 1) % 33) - 1) % 4
    if leap == -1:
        leap = 4
    return leap == 0


def gregorian_to_jalali(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    """Convert Gregorian (year, month, day) to Jalali (jy, jm, jd)."""
    g_d_m = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        355666
        + (365 * gy)
        + ((gy2 + 3) // 4)
        - ((gy2 + 99) // 100)
        + ((gy2 + 399) // 400)
        + gd
        + g_d_m[gm - 1]
    )
    jy = -1595 + (33 * (days // 12053))
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + (days // 31)
        jd = 1 + (days % 31)
    else:
        jm = 7 + ((days - 186) // 30)
        jd = 1 + ((days - 186) % 30)
    return jy, jm, jd


def jalali_to_gregorian(jy: int, jm: int, jd: int) -> tuple[int, int, int]:
    """Convert Jalali (year, month, day) to Gregorian (gy, gm, gd)."""
    if not (1 <= jm <= 12):
        raise ValueError(f"Invalid Jalali month: {jm}")
    max_d = 31 if jm <= 6 else (30 if jm <= 11 else (30 if is_jalali_leap(jy) else 29))
    if not (1 <= jd <= max_d):
        raise ValueError(f"Invalid Jalali day {jd} for {jy}/{jm}")

    jy += 1595
    days = -355668 + (365 * jy) + ((jy // 33) * 8) + (((jy % 33) + 3) // 4) + jd
    if jm < 7:
        days += (jm - 1) * 31
    else:
        days += ((jm - 7) * 30) + 186

    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        days -= 1
        gy += 100 * (days // 36524)
        days %= 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    sal_a = (
        0,
        31,
        29 if ((gy % 4 == 0 and gy % 100 != 0) or (gy % 400 == 0)) else 28,
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    )
    gm = 0
    while gm < 13 and gd > sal_a[gm]:
        gd -= sal_a[gm]
        gm += 1
    return gy, gm, gd


@dataclass(frozen=True)
class JalaliDate:
    year: int
    month: int
    day: int

    @classmethod
    def from_gregorian(cls, d: date) -> "JalaliDate":
        jy, jm, jd = gregorian_to_jalali(d.year, d.month, d.day)
        return cls(jy, jm, jd)

    def to_gregorian(self) -> date:
        gy, gm, gd = jalali_to_gregorian(self.year, self.month, self.day)
        return date(gy, gm, gd)

    def format_iso(self, persian_digits: bool = False) -> str:
        s = f"{self.year:04d}-{self.month:02d}-{self.day:02d}"
        return to_persian_digits(s) if persian_digits else s

    def format_long(self, persian_digits: bool = True) -> str:
        s = f"{self.day} {PERSIAN_MONTHS[self.month - 1]} {self.year}"
        return to_persian_digits(s) if persian_digits else s
