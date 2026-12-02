# stage-46 — اصلاح Splash/Login و QR پروکسی (PDF-02)

- **تاریخ:** 2026-12-03
- **شاخه:** `feature/b8-chat-folders-sort`
- **وضعیت:** پچ آمادهٔ اعتبارسنجی؛ هنوز به‌عنوان Done علامت نخورده است.

## مرحلهٔ ۱ — تحلیل عمیق
- `XtelWelcomeView` قبلاً سه انیمیشن جدا و callback خودکار ۴ثانیه‌ای داشت؛ dismiss زودهنگام، callback زمان‌دار را لغو نمی‌کرد و می‌توانست انیمیشن خروج دوم ایجاد کند.
- منطق QR در صفحهٔ خوش‌آمد و `ProxyListActivity` دو بار تکرار شده بود و با جست‌وجوی substring نوع لینک را تشخیص می‌داد؛ این روش لینک نامرتبط یا پارامترهای دارای واژهٔ socks را اشتباه طبقه‌بندی می‌کرد.
- تبدیل آبی به صورتی روی جدول رنگ فعال انجام می‌شد، اما حد اشباع ۰٫۲۵ رنگ‌های آبی پاستلی/کم‌اشباع را نادیده می‌گرفت.

## مرحلهٔ ۲ — کدنویسی پچ
- `patch_files/files/XtelProxyQr.java` اضافه شد: parser مشترک فقط `tg://proxy|socks|webproxy` و لینک‌های `t.me`/ `telegram.me` را می‌پذیرد؛ query خالی یا scheme/host نامعتبر رد می‌شود.
- `XtelWelcomeView.java` و اسکنر تنظیمات پروکسی از همین parser استفاده می‌کنند.
- انیمیشن‌های ورود در یک `AnimatorSet` مدیریت می‌شوند؛ auto-hide در dismiss حذف می‌شود، animatorها cancel می‌شوند و callback خروج فقط یک بار اجرا می‌شود. در detach نیز callbackها و animatorهای فعال پاک‌سازی می‌شوند.
- آستانهٔ اشباع تبدیل آبی در `Theme.xtelPinkifyColor` از ۰٫۲۵ به ۰٫۰۸ کاهش یافت تا آبی‌های روشن و پاستلی نیز به صورتی برند تبدیل شوند؛ hue window محدود باقی ماند تا رنگ‌های غیرآبی بی‌دلیل تغییر نکنند.
- workflow اعتبارسنجی نیز برای اجرای مولد آیکون و py_compile آن به‌روزرسانی شد؛ marker بیلد Release به stage-46 ارتقا یافت.

## مرحلهٔ ۳ — بازبینی خودکار
- parser فقط سه نوع پروکسی معتبر را قبول می‌کند و لینک‌های غیرمرتبط را به AndroidUtilities تحویل نمی‌دهد.
- هر دو مسیر اسکن از یک تابع مشترک استفاده می‌کنند تا رفتارشان واگرا نشود.
- مسیر auto-hide و dismiss دستی idempotent است؛ callback زمان‌دار و animator در خروج لغو می‌شوند.
- compile/patch application در GitHub Actions باید این تغییرات را تأیید کند؛ تا دریافت نتیجه، مورد PDF-02 باز می‌ماند.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های تغییرکرده: `XtelWelcomeView.java`، `XtelProxyQr.java`، `apply_patches.py`، `xtel-patch-validation.yml` و `xtel-release.yml`.
- `CHECKLIST.md` و `reports/BACKLOG.md` به‌روزرسانی شدند؛ `reports/PROGRESS.md` این مرحله را ثبت می‌کند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از سبزشدن اعتبارسنجی مورد PDF-02 بسته می‌شود؛ نوبت بعدی PDF-03 است: الگوریتم واقعی visit-frequency/last-visited در هر فولدر. وضعیت این مرحله تا پیش از CI زرد می‌ماند.
