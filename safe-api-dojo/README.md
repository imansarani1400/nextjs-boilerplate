# Safe API Dojo

**تمرینگاه آفلاین امنیت API** — ابزار خط فرمانی دوزبانه برای تمرین تشخیص کنترل‌های امنیتی جاافتاده، با پرونده‌های ساختگی و بدون اتصال شبکه.

به‌جای اسکن وب‌سایت‌ها، هر مرحله یک پروندهٔ آموزشی دارد: زمینهٔ حادثه، درخواست و پاسخ ساختگی، پرسش، سه راهنمای مرحله‌ای و مقایسهٔ الگوی ناامن با اصلاح امن‌تر. موضوع‌ها شامل BOLA/IDOR، mass assignment، کنترل دسترسی سطح تابع، افشای بیش‌ازحد داده و محدودسازی نرخ‌اند.

## شروع سریع

نیازمندی: Python 3.10 یا جدیدتر. پروژه فقط از کتابخانهٔ استاندارد پایتون استفاده می‌کند و هیچ اتصال شبکه‌ای ندارد.

```bash
cd safe-api-dojo
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -e .
safe-api-dojo --lang fa
```

بدون نصب هم می‌توان اجرا کرد:

```bash
python -m safe_api_dojo --lang en
```

## فرمان‌ها

```text
safe-api-dojo                    شروع همهٔ پرونده‌ها
safe-api-dojo --list             فهرست سناریوها
safe-api-dojo --challenge bola   اجرای یک سناریو با شناسه
safe-api-dojo --lang en          رابط انگلیسی (پیش‌فرض: فارسی)
```

شناسه‌های مرحله: `bola`, `mass-assignment`, `function-auth`, `data-exposure`, `rate-limit`.

در هر سؤال `H` یا `?` بزن تا راهنمای بعدی را ببینی. هر تمرین ۱۰۰ امتیاز دارد و استفاده از هر راهنما ۱۵ امتیاز کم می‌کند؛ پاسخ اشتباه امتیاز همان تمرین را نمی‌گیرد.

## محدوده و ایمنی

- این ابزار آفلاین است؛ درخواست HTTP نمی‌فرستد، پورت باز نمی‌کند و هدف واقعی نمی‌پذیرد.
- درخواست‌ها، پاسخ‌ها، شناسه‌ها و قطعه‌کدها کاملاً ساختگی‌اند.
- قطعه‌کدهای آسیب‌پذیر فقط متن آموزشی‌اند و در برنامه اجرا نمی‌شوند.
- پروژه مستقل و غیررسمی است و به هیچ شرکت یا محصولی وابستگی یا تأیید رسمی ندارد.

## توسعه و آزمون

```bash
python -m unittest discover -s tests -v
```

GitHub Actions با هر تغییر مرتبط، آزمون‌های واحد را اجرا می‌کند. برای افزودن سناریو، `safe_api_dojo/scenarios.py` را به‌روزرسانی کنید؛ اعتبارسنجی کاتالوگ وجود متن پرونده و دقیقاً سه راهنما به هر زبان را کنترل می‌کند.

## English

An offline bilingual terminal dojo for API security. Each fictional case includes context, a sample request and response, a multiple-choice question, three progressive hints, and illustrative unsafe/safer code. Hints reduce a correct challenge's 100 points by 15 each. It makes no network requests, opens no ports, accepts no real target, and never executes the unsafe snippets.

Install with `pip install -e .`, then run `safe-api-dojo --lang en`. Use `--list` to see challenges or `--challenge bola` to play one. Press `H` or `?` for a hint. Run tests with `python -m unittest discover -s tests -v`.
