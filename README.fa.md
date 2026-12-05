<p align="center"><a href="https://mrzroot.github.io/dadesaz/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/mrz-banner-dark.svg"><img src=".github/assets/mrz-banner-light.svg" alt="داده‌ساز (DADEHSAZ) — داده آزمایشی واقعی. صفر داده شخصی واقعی." width="100%"></picture></a></p>

<p align="center">
  <a href="LICENSE"><img alt="مجوز Apache-2.0" src="https://img.shields.io/github/license/mrzroot/dadesaz?style=flat-square"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3730a3?style=flat-square">
  <img alt="FastAPI و SQLite" src="https://img.shields.io/badge/exporters-JSONL%20%7C%20SQL%20%7C%20SQLite-0f766e?style=flat-square">
  <a href="https://github.com/mrzroot/dadesaz/commits"><img alt="آخرین کمیت" src="https://img.shields.io/github/last-commit/mrzroot/dadesaz?style=flat-square"></a>
</p>

<p align="center"><a href="https://mrzroot.github.io/dadesaz/?lang=fa">سایت و کارگاه زنده</a> · <a href="README.md">English README</a> · <a href="CHANGELOG.md">تغییرات</a> · <a href="CONTRIBUTING.md">مشارکت</a></p>

# داده‌ساز (DADEHSAZ) — دادهٔ آزمایشی واقعی. صفر دادهٔ شخصی واقعی.

**داده‌ساز** کارخانه تولید دادهٔ مصنوعی فارسی است که داده‌های رابطه‌ای، تکرارپذیر و ایمن را بدون نیاز به هیچ دادهٔ شخصی واقعی یا سرویس پولی تولید می‌کند.

## قابلیت‌های کلیدی
- پشتیبانی بومی از نام‌های فارسی، آدرس و استان/شهر، قیمت‌گذاری تومان و ریال و تبدیل دقیق تقویم جلالی و میلادی.
- تضمین سلامت ارجاعی (کلید خارجی یک‌به‌چند و چندبه‌چند)، یکتایی، نرخ مقدار تهی (`null_rate`) و بذر قطعی (`seed`).
- ۱۰ قالب آمادهٔ فارسی (تجارت الکترونیک، انبارداری، CRM، فروشگاه آنلاین، پشتیبانی، اشتراک، SaaS، رزرواسیون، آموزش و منابع انسانی).
- خروجی JSON، JSONL، CSV، SQL، SQLite و Parquet اختیاری.
- رعایت کامل حریم خصوصی: شماره‌های غیرقابل‌مسیریابی `0900-000-XXXX` و شناسه‌های `TEST-IR-...`.

## شروع سریع
```bash
dadesaz init
dadesaz templates list
dadesaz generate --schema ./schema.yaml --count 10000 --seed 42 --format jsonl
dadesaz serve
```
