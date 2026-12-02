# stage-48 — Grid و Ghost Preview (PDF-04)

- **تاریخ:** 2026-12-03
- **شاخه:** `feature/b8-chat-folders-sort`
- **وضعیت:** پچ آمادهٔ validation؛ build APK نهایی هنوز منتظر است.

## مرحلهٔ ۱ — تحلیل عمیق
- Grid قبلی ۲ تا ۴ ستون داشت و بر اساس حداقل عرض ۱۱۲dp محاسبه می‌شد؛ خواستهٔ جدید ۴ یا ۵ ستون است.
- Grid فقط badge تعداد unread داشت و راه مستقل برای پیش‌نمایش پیام‌ها نداشت؛ در List، کلیک روی badge برای Ghost Preview استفاده می‌شد.
- Ghost Preview تا ۲۰ پیام را می‌خواند، اما timeout callback پس از اتمام کار باقی می‌ماند و درخواست‌های وابسته به class GUID صریحاً لغو نمی‌شدند.
- مسیر preview باید به حساب همان Fragment متصل باشد؛ استفاده از `UserConfig.selectedAccount` می‌توانست در چندحسابی، حساب فعال UI را با حساب انتخاب‌شدهٔ سراسری اشتباه بگیرد.

## مرحلهٔ ۲ — کدنویسی پچ
- `XtelGridView`: حداقل ۴ و حداکثر ۵ ستون، محاسبهٔ مجدد با `onSizeChanged`، observer تم برای بازسازی رنگ پس‌زمینهٔ preview، و آیکون چشم مستقل در پایین هر tile اضافه شد.
- badge unread در بالای tile باقی ماند؛ لمس آیکون چشم به callback جداگانه می‌رود و چت را باز نمی‌کند.
- `xtel_preview.xml` یک vector drawable مستقل است؛ رنگ آن با `ThemeBind.colorFilter` در تم روشن/تاریک تطبیق می‌یابد. متن دسترس‌پذیری `XtelPreviewMessages` نیز اضافه شد.
- `DialogsActivity` از طریق `XtelGridView.Source.xtelPreviewDialog` همان `XtelGhostPreview` را باز می‌کند؛ بازکردن چت از tile همچنان مسیر عادی Telegram است.
- `XtelGhostPreview` اکنون account را از Fragment می‌گیرد، timeout را cancel می‌کند و درخواست‌های متصل به class GUID را در پایان/timeout لغو می‌کند؛ سقف ۲۰ پیام و عدم ارسال read receipt حفظ شده است.

## مرحلهٔ ۳ — بازبینی خودکار
- تعداد ستون‌ها در بازهٔ ۴–۵ محدود است و با تغییر عرض صفحه به‌روزرسانی می‌شود.
- badge و preview دو کنترل مجزا هستند؛ preview به‌صورت child clickable عمل می‌کند و کلیک والد همچنان چت را باز می‌کند.
- Ghost Preview فقط `loadMessages` را اجرا می‌کند و هیچ `markDialogAsRead` یا `readHistory` ندارد؛ seen فقط با بازکردن ChatActivity فعال می‌شود.
- observerهای `dialogsNeedReload` و `didSetNewTheme` هنگام detach حذف می‌شوند؛ timeout و request نیز در `finish()` پاک‌سازی می‌شوند.
- exact-match و کامپایل نهایی باید در validation/build بعد از commit تأیید شوند.

## مرحلهٔ ۴ — مستندسازی
- فایل‌ها: `XtelGridView.java`، `XtelGhostPreview.java`، `xtel_preview.xml` و `apply_patches.py`.
- `CHECKLIST.md` و `reports/BACKLOG.md` وضعیت PDF-04 را به «پچ آماده، CI مانده» تغییر دادند.
- `reports/PROGRESS.md` stage-48 را ثبت کرد؛ فایل نیازمندی‌ها نیز یادداشت اجرای PDF-04 را دریافت کرد.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از سبزشدن validation، PDF-04 بسته می‌شود. مورد بعدی PDF-05 است: منوی پیام Plus با اکشن‌های غیرتکراری نسبت به تلگرام رسمی. اصلاحات List و top inset مطابق PDF-17 در نوبت خود باقی می‌مانند.


## نتیجهٔ پس از commit
- Patch validation run `46989054298` (run 18) سبز شد: Python syntax، clone upstream، اعمال exact-match پچ‌ها و بررسی منابع/manifest موفق شدند.
- Release build run `46988457115` (run 40) همچنان در حال ساخت دو ABI بود؛ کامپایل نهایی PDF-04 هنوز تأیید نشده است.
