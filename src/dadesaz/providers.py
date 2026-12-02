"""Persian synthetic localization providers with strict privacy/safety guardrails.

SAFETY GUARANTEES:
- Zero real personal records or scraped data.
- Phone numbers use non-routable 0900-000-XXXX placeholders by default.
- National identifiers use explicit TEST-IR-XXXXXXXXXX synthetic labels.
- Payment card strings use 0000-TEST-XXXX-XXXX non-Luhn synthetic placeholders.
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from faker import Faker

from dadesaz.jalali import JalaliDate, to_persian_digits

FIRST_NAMES_FEMALE = (
    "سارا", "نگار", "مریم", "زهرا", "فاطمه", "نرگس", "مهسا", "شادی", "پریسا", "آرزو",
    "نیلوفر", "الهام", "مینا", "سمیرا", "نازنین", "شیوا", "ترانه", "بهاره", "سپیده", "رها",
)

FIRST_NAMES_MALE = (
    "علی", "محمدرضا", "حسین", "امیر", "سعید", "مهدی", "پویا", "آرش", "کیان", "فرهاد",
    "بهرام", "سینا", "دانیال", "پارسا", "نیما", "سهراب", "رامین", "احسان", "کسری", "کاوه",
)

LAST_NAMES = (
    "زارع", "رضایی", "محمدی", "کریمی", "موسوی", "حسینی", "احمدی", "صادقی", "جعفری", "باقری",
    "اکبری", "کاظمی", "فرهادی", "شریفی", "طاهری", "نوری", "رحیمی", "مرادی", "رشیدی", "یزدانی",
    "خراسان‌پور", "تهرانی", "اصفهانی", "شیرازی", "مشهدی", "فلاح", "اسدی", "قاسمی",
)

PROVINCES_CITIES = (
    ("تهران", "تهران", ("ولیعصر", "انقلاب", "شریعتی", "سعادت‌آباد", "پاسداران")),
    ("خراسان رضوی", "مشهد", ("وکیل‌آباد", "احمدآباد", "سجاد", "امام رضا", "کوهسنگی")),
    ("اصفهان", "اصفهان", ("چهارباغ", "نظر شرقی", "جلفا", "سی‌وسه‌پل", "ملک‌شهر")),
    ("فارس", "شیراز", ("معالی‌آباد", "عفیف‌آباد", "زنده", "ستارخان", "فرهنگ‌شهر")),
    ("آذربایجان شرقی", "تبریز", ("ولیعصر", "آبرسان", "شریعتی", "ائل‌گلی", "باغمیشه")),
    ("البرز", "کرج", ("جهان‌شهر", "عظیمیه", "گوهردشت", "مهرشهر", "باغستان")),
    ("مازندران", "ساری", ("فرهنگ", "قارن", "پیوندی", "امیر مازندرانی", "خزر")),
    ("گیلان", "رشت", ("گلسار", "منظریه", "مطهری", "بیستون", "معلم")),
    ("یزد", "یزد", ("صفائیه", "کاشانی", "امام خمینی", "جمهوری", "آزادی")),
    ("کرمان", "کرمان", ("جمهوری", "آزادی", "شفا", "هزارویک‌شب", "بهشتی")),
)

PERSIAN_PRODUCT_NOUNS = (
    "کیبورد مکانیکی", "دفترچه یادداشت", "ماگ سرامیکی", "کوله‌پشتی شهری", "هدفون بی‌سیم",
    "چراغ مطالعه", "قهوه‌ساز دستی", "کتاب برنامه‌نویسی", "پایه مانیتور", "موس ارگونومیک",
    "تیشرت نخی", "شارژر فست", "اسپیکر رومیزی", "ساعت هوشمند", "پاوربانک ۲۰۰۰۰",
)

PERSIAN_PRODUCT_ADJS = (
    "حرفه‌ای", "کلاسیک", "نسل جدید", "اقتصادی", "ویژه", "ضدآب", "سبک", "ممتاز", "مدرن", "ساده",
)

PERSIAN_SENTENCES = (
    "کیفیت ساخت بسیار مناسب و ارسال سریع در بسته‌بندی استاندارد.",
    "سامانه در محیط آزمایشی با داده‌های مصنوعی بررسی و تأیید شد.",
    "درخواست پشتیبانی برای بررسی وضعیت سفارش و به‌روزرسانی فاکتور ثبت گردید.",
    "پیشنهاد می‌شود پیش از انتشار نسخهٔ جدید، همهٔ سناریوهای راست‌به‌چپ آزمایش شوند.",
    "تراکنش آزمایشی بدون اتصال به درگاه واقعی در محیط محلی شبیه‌سازی شد.",
    "گزارش عملکرد ماهانه با تاریخ جلالی و واحد تومان ذخیره شد.",
)

PERSIAN_COMPANY_PREFIXES = ("فناوری", "داده‌پردازان", "رایانه", "هوشمندسازان", "نوآوران", "پارس‌تک", "کدنگار")
PERSIAN_COMPANY_SUFFIXES = ("فردا", "سبز", "آسیا", "نگار", "پویا", "گستر", "همراه")


class PersianSyntheticProvider:
    """Seeded Persian synthetic data generator with safety guarantees."""

    def __init__(self, seed: int = 42, phone_prefix: str = "0900-000") -> None:
        self.rng = random.Random(seed)
        self.faker = Faker("fa_IR")
        self.faker.seed_instance(seed)
        self.phone_prefix = phone_prefix

    def first_name(self) -> str:
        pool = FIRST_NAMES_FEMALE + FIRST_NAMES_MALE
        return self.rng.choice(pool)

    def last_name(self) -> str:
        return self.rng.choice(LAST_NAMES)

    def full_name(self) -> str:
        return f"{self.first_name()} {self.last_name()}"

    def company(self) -> str:
        return f"شرکت {self.rng.choice(PERSIAN_COMPANY_PREFIXES)} {self.rng.choice(PERSIAN_COMPANY_SUFFIXES)}"

    def province_city(self) -> tuple[str, str, str]:
        prov, city, streets = self.rng.choice(PROVINCES_CITIES)
        street = self.rng.choice(streets)
        return prov, city, street

    def province(self) -> str:
        return self.province_city()[0]

    def city(self) -> str:
        return self.province_city()[1]

    def address(self) -> str:
        prov, city, street = self.province_city()
        alley = self.rng.randint(1, 40)
        plaque = self.rng.randint(1, 199)
        return f"استان {prov}، شهر {city}، خیابان {street}، کوچهٔ {to_persian_digits(str(alley))}، پلاک {to_persian_digits(str(plaque))} (نشانی آزمایشی)"

    def postal_code(self) -> str:
        # Clearly synthetic non-routable postal pattern starting with 00000
        return f"00000-{self.rng.randint(10000, 99999)}"

    def phone(self) -> str:
        # Non-routable placeholder phone number by default (0900-000-XXXX)
        suffix = self.rng.randint(1000, 9999)
        return f"{self.phone_prefix}-{suffix}"

    def synthetic_national_id(self) -> str:
        # Explicitly marked test-only identifier, never usable as a real Iranian National ID
        return f"TEST-IR-{self.rng.randint(10000000, 99999999)}"

    def synthetic_card_number(self) -> str:
        # Non-routable, non-Luhn test placeholder
        return f"0000-TEST-{self.rng.randint(1000, 9999)}-{self.rng.randint(1000, 9999)}"

    def email(self, index: int = 0) -> str:
        slug = self.rng.choice(["user", "member", "dev", "tester", "customer", "client"])
        num = self.rng.randint(100, 9999)
        return f"{slug}.{index}.{num}@example.invalid"

    def text(self) -> str:
        return self.rng.choice(PERSIAN_SENTENCES)

    def product_name(self) -> str:
        return f"{self.rng.choice(PERSIAN_PRODUCT_NOUNS)} {self.rng.choice(PERSIAN_PRODUCT_ADJS)}"

    def jalali_date(self, start_year: int = 2022, end_year: int = 2026, persian_digits: bool = False) -> str:
        start = date(start_year, 1, 1)
        end = date(end_year, 12, 28)
        delta = (end - start).days
        g = start + timedelta(days=self.rng.randint(0, max(1, delta)))
        return JalaliDate.from_gregorian(g).format_iso(persian_digits=persian_digits)

    def gregorian_date(self, start_year: int = 2022, end_year: int = 2026) -> str:
        start = date(start_year, 1, 1)
        end = date(end_year, 12, 28)
        delta = (end - start).days
        g = start + timedelta(days=self.rng.randint(0, max(1, delta)))
        return g.isoformat()

    def price_toman(self, min_val: int = 50_000, max_val: int = 25_000_000) -> int:
        step = 10_000
        return self.rng.randrange(min_val, max_val + step, step)

    def format_toman(self, amount: int) -> str:
        formatted = f"{amount:,}".replace(",", "٬")
        return f"{to_persian_digits(formatted)} تومان"

    def format_rial(self, amount_toman: int) -> str:
        rial = amount_toman * 10
        formatted = f"{rial:,}".replace(",", "٬")
        return f"{to_persian_digits(formatted)} ریال"
