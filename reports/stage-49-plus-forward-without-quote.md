# stage-49 — منوی Plus: Forward without quoting (PDF-05)

- **تاریخ:** 2026-12-03
- **شاخه:** `feature/b8-chat-folders-sort`
- **وضعیت:** کد پچ آمادهٔ validation؛ build APK بعد از آن لازم است.

## مرحلهٔ ۱ — تحلیل عمیق
- تصویر PDF صفحهٔ ۲ شامل Reply، Copy، Copy selection of text، Copy Link، Forward، Forward without quoting، Pin و Translate است.
- بررسی سورس upstream نشان داد Reply/Copy/Copy Link/Forward/Pin/Translate از قبل در منوی رسمی وجود دارند و text selection نیز با `TextSelectionHelper` پیاده‌سازی شده است؛ بنابراین اضافه‌کردن دوبارهٔ آن‌ها باعث duplicate می‌شد.
- قابلیت غایب، Forward without quoting است. در `SendMessagesHelper` پارامتر `forwardFromMyName` به فیلد API یعنی `drop_author` نگاشت می‌شود؛ این همان رفتار لازم برای حذف attribution منبع در پیام فورواردشده است.

## مرحلهٔ ۲ — کدنویسی پچ
- گزینهٔ مستقل `OPTION_XTEL_FORWARD_WITHOUT_QUOTE` با شناسهٔ ۱۲۱ بعد از گزینهٔ رسمی Forward اضافه شد.
- گزینه فقط وقتی `canForward` برقرار است نمایش داده می‌شود و برای پیام‌های hidden-sensitive نیز مانند Forward رسمی حذف می‌شود.
- مقصدها همچنان با DialogsActivity انتخاب می‌شوند؛ یک flag اختصاصی همراه آن می‌رود.
- در ارسال مستقیم چندمقصدی، `xtelDropAuthor` به‌عنوان پارامتر `forwardFromMyName` ارسال می‌شود.
- در ارسال تک‌مقصدی، flag در ChatActivity مقصد به `MessagePreviewParams.hideForwardSendersName` تبدیل می‌شود تا preview و ارسال نهایی با همان رفتار هماهنگ باشند.
- آیکون برداری مستقل و رشتهٔ دسترس‌پذیر/قابل‌ترجمه اضافه شدند؛ مسیر رسمی Forward بدون تغییر باقی می‌ماند.

## مرحلهٔ ۳ — بازبینی خودکار
- گزینهٔ جدید فقط یک اکشن غایب است؛ هیچ‌یک از گزینه‌های رسمی تکرار نشده‌اند.
- پیام‌های protected/hidden-sensitive از مسیر جدید عبور نمی‌کنند.
- مسیر single-target از preview موجود Telegram استفاده می‌کند و multi-target از همان `SendMessagesHelper` رسمی با `drop_author=true` استفاده می‌کند؛ API جدید یا درخواست شبکهٔ جداگانه اضافه نشده است.
- exact-match، resource validation و Java compilation باید در CI پس از commit تأیید شوند.

## مرحلهٔ ۴ — مستندسازی
- فایل‌ها: `apply_patches.py` و `xtel_forward_no_quote.xml`.
- `CHECKLIST.md`، `reports/BACKLOG.md` و `docs/Xtel_Requirements_2026-12-03.txt` به‌روزرسانی شدند.
- `reports/PROGRESS.md` stage-49 را ثبت می‌کند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از سبزشدن validation، PDF-05 بسته می‌شود. مورد بعدی PDF-06 است: یکپارچه‌سازی و ثبت تمام تنظیمات اختصاصی در Xtel Settings.


## نتیجهٔ پس از commit
- Patch validation run `46989742216` (run 19) سبز شد: Python syntax، clone upstream، exact-match patch application و resource/manifest validation موفق شدند.
- Release build برای این مرحله هنوز جداگانه اجرا نشده؛ کامپایل نهایی در build بعدی تأیید می‌شود.
