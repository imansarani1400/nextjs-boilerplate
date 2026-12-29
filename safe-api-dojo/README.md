# Safe API Dojo

**تمرینگاه آفلاین امنیت API** — یک ابزار خط فرمان برای تمرین تشخیص کنترل‌های امنیتی جاافتاده، با مثال‌های ساختگی و بدون اتصال شبکه.

Safe API Dojo به‌جای اسکن وب‌سایت‌ها، سناریوهای آموزشیِ بی‌خطر را اجرا می‌کند: BOLA/IDOR، mass assignment، کنترل دسترسی سطح تابع، افشای بیش‌ازحد داده و محدودسازی نرخ. هر مرحله انتخاب‌های چندگزینه‌ای، نمونهٔ کد آسیب‌پذیرِ صرفاً نمایشی، نسخهٔ ایمن‌تر و توضیح کوتاه دارد.

## شروع سریع

نیازمندی: Python 3.10 یا جدیدتر. این پروژه فقط از کتابخانهٔ استاندارد پایتون استفاده می‌کند و هیچ اتصال شبکه‌ای ندارد.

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
safe-api-dojo                    شروع همهٔ سناریوها
safe-api-dojo --list             فهرست سناریوها
safe-api-dojo --challenge bola   اجرای یک سناریو با شناسه
safe-api-dojo --lang en          رابط انگلیسی (پیش‌فرض: فارسی)
```

شناسه‌های مرحله: `bola`, `mass-assignment`, `function-auth`, `data-exposure`, `rate-limit`.

## محدوده و ایمنی

- این ابزار آفلاین است؛ درخواست HTTP نمی‌فرستد، پورت باز نمی‌کند و هدف واقعی نمی‌پذیرد.
- قطعه‌کدهای آسیب‌پذیر فقط متن آموزشی‌اند و در برنامه اجرا نمی‌شوند.
- از این تمرینگاه برای ارزیابی مجازِ سامانه‌های خودتان استفاده کنید؛ برای تست سامانه‌های دیگران، مجوز کتبی لازم است.
- پروژه مستقل و غیررسمی است و به هیچ شرکت یا محصولی وابستگی یا تأیید رسمی ندارد.

## توسعه و آزمون

```bash
python -m unittest discover -s tests -v
```

مشارکت‌ها با pull request خوش‌آمدند. برای افزودن سناریو، `safe_api_dojo/scenarios.py` را به‌روزرسانی کنید و تست‌های کاتالوگ را اجرا کنید.

## English

A small offline terminal dojo for learning API security controls. It teaches five common failure patterns through fictional, multiple-choice scenarios and compares illustrative unsafe code with safer patterns. It makes no network requests, opens no ports, and never executes the intentionally unsafe snippets.

Install with `pip install -e .`, then run `safe-api-dojo --lang en`. Use `--list` to see scenarios or `--challenge bola` to play one. Run tests with `python -m unittest discover -s tests -v`.
