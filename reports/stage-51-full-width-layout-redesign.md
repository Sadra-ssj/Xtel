# stage-51 — بازطراحی Full-width messages (PDF-07)

- **تاریخ:** 2026-12-03
- **شاخه:** `feature/b8-chat-folders-sort`
- **وضعیت:** patch validation سبز؛ build APK و بازبینی بصری همچنان لازم است.

## مرحلهٔ ۱ — تحلیل عمیق
- PDF-07 می‌خواهد متن کوتاه/بلند، عکس، ویدئو، فایل، لینک و سایر پیام‌ها یک عرض یکنواخت داشته باشند و در RTL/LTR از نظر جای‌گیری و ابعاد به‌هم نریزند.
- بررسی پچ فعلی نشان داد عرض نهایی عمدتاً در انتهای `setMessageObject` اعمال می‌شد؛ بنابراین برخی child layoutها (به‌خصوص document/map/media) قبلاً با عرض کوچک ساخته شده بودند.
- در `mediaBackground`، عرض فقط وقتی از target بزرگ‌تر بود clamp می‌شد؛ تصویر portrait باریک می‌ماند و پس‌زمینهٔ حباب نیز کوچک می‌ماند. تصاویر باریک هم با x پیش‌فرض به یک سمت می‌چسبیدند.
- محاسبهٔ inset آواتار در `MessageObject` و `ChatMessageCell` از دو predicate متفاوت استفاده می‌کرد؛ همین اختلاف می‌توانست text width و bubble width را از هم جدا کند.

## مرحلهٔ ۲ — کدنویسی پچ
- helper جدید `applyXtelFullWidthWidth()` عرض هدف را داخل مسیر `calcBackgroundWidth` اعمال می‌کند؛ هم در دو early-return و هم پس از محاسبهٔ عادی. در نتیجه فایل، لینک، نقشه، متن و مدیا پیش از ساخت child layout عرض نهایی را می‌بینند.
- `applyXtelFullWidth()` در پایان نیز همان target را به‌عنوان guard نهایی اعمال می‌کند.
- predicate ستون آواتار در `ChatMessageCell` با `MessageObject.needDrawAvatarInternal()` یکسان شد؛ دسترسی این متد از private به public تغییر کرد تا هر دو اندازه‌گیری یک منبع حقیقت داشته باشند.
- حباب‌های media اکنون target کامل را می‌گیرند؛ عکس/ویدئو نسبت تصویر اصلی را حفظ می‌کنند و اگر به‌دلیل سقف ارتفاع باریک‌تر شدند، با محاسبهٔ `getBackgroundDrawableLeft()` در مرکز حباب قرار می‌گیرند.
- متن و لینک‌ها از محاسبهٔ stock RTL/LTR و bidi استفاده می‌کنند؛ هیچ جهت ثابت یا alignment اجباری تزریق نشده است.

## مرحلهٔ ۳ — بازبینی خودکار
- نسبت ابعاد تصویر حفظ می‌شود؛ هیچ کشیدگی افقی/عمودی ایجاد نمی‌شود. سقف ارتفاع تصویر همچنان بر اساس عرض هدف و ۶۰٪ ارتفاع صفحه محدود است.
- عرض هدف از `XtelFullWidth` می‌آید و سقف آن parent width است؛ در split-screen یا topics column از عرض ردیف خارج نمی‌شود.
- زمان/متادیتای پیام با `availableTimeWidth` محدود می‌شود تا متن از حباب بیرون نزند.
- آلبوم‌ها، استیکرها، round video، story منقضی و compact-in بدون حباب از تغییر مستثنا هستند تا ساختار بومی Telegram نشکند.
- Run 22 (`46991867899`) تمام مراحل patch validation را با موفقیت گذراند: syntax/archive، clone upstream، exact-match patch application و resource/manifest validation. این workflow کامپایل Java یا ساخت APK انجام نمی‌دهد؛ بنابراین آن دو همچنان باز هستند.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های مؤثر: `XtelFullWidth.java`، `MessageObject.java` و `ChatMessageCell.java` از طریق `apply_patches.py`.
- `CHECKLIST.md`، `reports/BACKLOG.md`، `reports/PROGRESS.md` و فایل نیازمندی‌ها به‌روزرسانی شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از سبزشدن validation، PDF-07 بسته می‌شود. مورد بعدی PDF-08 است: بازطراحی ظاهری مینیمال/حرفه‌ای کل برنامه بدون حذف قابلیت‌های اصلی تلگرام و بدون duplicate شدن گزینه‌ها.


## بازبینی CI — تلاش اول
- Run 21 در مرحلهٔ اعمال پچ متوقف شد؛ پیام دقیق: برای anchor مربوط به `backgroundWidth = maxChildWidth + dp(31)` دو match وجود داشت، اما پچ اول `count=1` می‌خواست.
- این خطا ناشی از دو early-return مشابه در سورس upstream بود، نه خطای کد جاوا.
- پچ اصلاح شد تا همان دو مورد را با `count=2` جایگزین کند؛ هیچ تغییر مستقیمی در سورس clone انجام نشده است.
- اصلاح با `count=2` در Run 22 روی clone تازه اعمال شد و کل patch validation سبز شد.
