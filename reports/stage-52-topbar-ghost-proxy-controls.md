# stage-52 — Top bar، Ghost indicator و Proxy/Ghost quick controls (PDF-10)

- **تاریخ:** 2026-12-03
- **شاخه:** `feature/b8-chat-folders-sort`
- **وضعیت:** پچ ثبت‌نشده تا زمان CI؛ APK compile هنوز انجام نشده است.

## مرحلهٔ ۱ — تحلیل عمیق
- PDF-10 سه الزام مشخص دارد: Xtel title در نوار بالا ثابت و خوش‌چین بماند؛ هنگام فعال بودن Ghost یک نشانگر در نوار بالا دیده شود؛ و منوی سه‌نقطه دو کنترل Proxy و Ghost Mode برای روشن/خاموش‌کردن داشته باشد.
- upstream تلگرام از قبل Proxy engine و صفحهٔ Proxy را دارد؛ مسیر امن، استفاده از همان `SharedConfig`، `ConnectionsManager.setProxySettings` و `NotificationCenter.proxySettingsChanged` است، نه ساخت یک سیستم پروکسی موازی.
- Ghost Mode از قبل در `XtelChatFolders` به‌صورت account-scoped ذخیره می‌شود؛ UI جدید باید دقیقاً همان preference را تغییر دهد تا Settings و overflow از هم جدا نشوند.

## مرحلهٔ ۲ — کدنویسی پچ
- یک آیکون برداری اختصاصی `xtel_ghost_mode.xml` اضافه شد.
- action item مستقل در action bar اضافه شد؛ حالت selected و alpha آن از preference حساب جاری خوانده می‌شود و لمس آن همان Ghost Mode مرکزی را تغییر می‌دهد.
- در منوی سه‌نقطه دو ردیف checked اضافه شد:
  - Ghost Mode: از `XtelChatFolders.ghostMode/setGhostMode` استفاده می‌کند.
  - Proxy: پروکسی فعلی را با موتور اصلی Telegram فعال/غیرفعال می‌کند، تنظیمات proxy را در global preferences ذخیره می‌کند و notification استاندارد را منتشر می‌کند.
- اگر هیچ proxy تعریف نشده باشد، کاربر به صفحهٔ رسمی Proxy هدایت می‌شود؛ وضعیت روشنِ ساختگی نمایش داده نمی‌شود.

## مرحلهٔ ۳ — بازبینی خودکار
- هیچ API یا تنظیم پروتکل/رمزنگاری تغییر نمی‌کند.
- proxy از currentProxy و proxyList رسمی استفاده می‌کند؛ هیچ endpoint یا credential جدیدی ساخته نمی‌شود.
- Ghost preference با Xtel Settings مشترک است و برای هر account جدا می‌ماند.
- خطر باقی‌مانده: باید CI exact-match، resource validation و Java compile را اجرا کند؛ همچنین عرض action bar با search و hamburger در APK بررسی شود.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های تغییر: `patch_files/apply_patches.py` و `patch_files/files/xtel_ghost_mode.xml`.
- Checklist و Backlog وضعیت PDF-10 را به «پچ اضافه شده، validation مانده» تغییر دادند.
- PDF-09 نیز به‌عنوان محدودیت پلتفرم ثبت می‌شود: اپ نمی‌تواند Google Play Protect را خاموش یا تضمین کند که نصب بدون هشدار انجام شود؛ bypass امنیتی اضافه نمی‌شود.

## مرحلهٔ ۵ — حرکت به مورد بعدی
مورد بعدی PDF-11 است: اصلاح هم‌پوشانی کادر Search با دکمهٔ hamburger در نوار بالا. این مورد با بررسی اندازه‌گیری RTL/LTR و فضای action menu روی سورس upstream انجام می‌شود.


## اصلاح پس از CI
- Run 23 (47057633190) قبل از رسیدن به پچ PDF-10 متوقف شد: رشتهٔ anchor در پایتون به‌صورت literal \`\\\\n\` ثبت شده بود و با newline واقعی upstream تطبیق نمی‌کرد.
- escaping در پچ اصلاح شد و در commit \`3da0ed9\` ثبت شد؛ Run 24 برای اعتبارسنجی مجدد آغاز شد.


## نتیجهٔ CI و اصلاح رفتار نشانگر
- Run 24 (47058002028) با نتیجهٔ success تمام شد: همهٔ پچ‌ها exact-match شدند، ۱۷ XML resource و manifest اعتبارسنجی شدند.
- در بازبینی پس از CI، رفتار نشانگر با متن PDF دقیق‌تر شد: آیکون Ghost فقط وقتی Ghost Mode فعال است نمایش داده می‌شود؛ هنگام برگشت از Xtel Settings نیز وضعیت آیکون از preference حساب جاری دوباره خوانده می‌شود.
- این اصلاح تکمیلی در stage-54 ثبت شده است؛ APK compile هنوز مانده.
