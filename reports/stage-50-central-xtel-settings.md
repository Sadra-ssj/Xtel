# stage-50 — Xtel Settings مرکزی (PDF-06)

- **تاریخ:** 2026-12-03
- **شاخه:** `feature/b8-chat-folders-sort`
- **وضعیت:** کد پچ آمادهٔ validation؛ build APK بعد از آن لازم است.

## مرحلهٔ ۱ — تحلیل عمیق
- PDF-06 می‌خواهد هر قابلیت و تنظیم اختصاصی Xtel در یک صفحهٔ مستقل و منظم ثبت شود.
- صفحهٔ قبلی فقط دو گزینهٔ Ghost Mode و Full-width messages داشت؛ تنظیمات آیکون برنامه، حالت نوار فولدرها، sort و layout پیش‌فرض در آن دیده نمی‌شدند.
- Sort و layout باید امکان override per-folder را حفظ کنند؛ یک تنظیم سراسری نباید انتخاب اختصاصی هر فولدر را بازنویسی کند.

## مرحلهٔ ۲ — کدنویسی پچ
- `XtelSettingsActivity` به چهار بخش Appearance، Chats، Privacy و Messages بازطراحی شد.
- تنظیمات مرکزی: انتخاب آیکون Xtel (Default/Gold/Bronze/Purple)، نمایش تب فولدرها به‌صورت icons-only، default folder layout (List/Grid)، default folder sort (More & Last Seen/Newest message)، Ghost Mode و Full-width messages.
- `XtelChatFolders` کلیدهای سراسری default sort/layout را اضافه کرد. فولدرهایی که override ذخیره‌شده دارند همان مقدار خود را نگه می‌دارند؛ فقط فولدرهای بدون override از مقدار سراسری استفاده می‌کنند.
- انتخاب آیکون از `LauncherIconController` رسمی استفاده می‌کند و aliasهای دیگر را غیرفعال می‌کند.
- هنگام بازگشت به `DialogsActivity`، عنوان فولدر، layout فعال و اندازه/نمایش نوار تب‌ها دوباره اعمال می‌شود تا تنظیمات فوراً دیده شوند.

## مرحلهٔ ۳ — بازبینی خودکار
- همهٔ کنترل‌ها با کلیدهای SharedPreferences مستقل از هر حساب ذخیره می‌شوند؛ sort/layout per-folder همچنان از قبل حفظ می‌شوند.
- مقادیر نامعتبر default sort/layout نرمال‌سازی می‌شوند.
- تغییر default sort، cache را پاک می‌کند و فهرست را دوباره مرتب می‌کند؛ تغییر default layout، cache را پاک می‌کند و layout در بازگشت به صفحه دوباره اعمال می‌شود.
- ردیف‌های value/check/info جدا هستند و فقط ردیف‌های قابل‌تغییر کلیک‌پذیرند.
- exact-match، resource validation و Java compilation باید در CI پس از commit تأیید شوند.

## مرحلهٔ ۴ — مستندسازی
- فایل‌ها: `XtelSettingsActivity.java`، `XtelChatFolders.java` و `apply_patches.py`.
- رشته‌های جدید UI برای چهار بخش و گزینه‌های تنظیمات اضافه شدند.
- `CHECKLIST.md`، `reports/BACKLOG.md`، `reports/PROGRESS.md` و فایل نیازمندی‌ها به‌روزرسانی شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از سبزشدن validation، PDF-06 بسته می‌شود. مورد بعدی PDF-07 است: بازطراحی کامل Full-width messages برای متن، عکس، ویدئو، لینک، RTL/LTR و کیفیت ابعاد.


## نتیجهٔ پس از commit
- Patch validation run `46990414145` (run 20) سبز شد: Python syntax، clone upstream، exact-match patch application و resource/manifest validation موفق شدند.
- Release APK برای stage-50 هنوز جداگانه ساخته نشده؛ کامپایل نهایی در build بعدی بررسی می‌شود.
