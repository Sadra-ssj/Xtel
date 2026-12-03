# stage-58 — اکشن‌های نوار Select (PDF-16)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- تصویر PDF-16 برای پیام‌های قابل فوروارد، اکشن‌های Share، Save to cloud، Copy، Forward without quote و Forward را نشان می‌دهد؛ برای پیام‌های مالک، Edit و Delete نیز دیده می‌شوند.
- ChatActivity در upstream از ActionMode مشترک برای Select استفاده می‌کند؛ بنابراین اکشن‌های جدید باید به همان ActionMode وصل شوند تا permission، selection و cleanup رسمی حفظ شوند.

## مرحلهٔ ۲ — کدنویسی پچ
- دو شناسهٔ مستقل 77 و 78 اضافه شدند: xtel_forward_without_quote و xtel_save_to_cloud.
- Save to Saved Messages از MessagesStorage.TopicKey.of(selfId, 0) و ChatActivity.didSelectDialogs استفاده می‌کند؛ همان مسیر native برای ارسال پیام‌های انتخاب‌شده اجرا می‌شود.
- Forward without quoting از overload جدید openForward(fromActionBar, withoutQuote) استفاده می‌کند و فلگ xtelForwardWithoutQuote را در آرگومان DialogsActivity قرار می‌دهد؛ مقصد همچنان از drop_author موجود استفاده می‌کند.
- Select All، Copy، Share، Edit، Delete و Forward رسمی حذف یا بازنویسی نشدند.

## مرحلهٔ ۳ — بازبینی خودکار
- اگر پیام‌ها قابل فوروارد نباشند، دو اکشن جدید به ActionMode اضافه نمی‌شوند.
- Save to Saved Messages پیش از ارسال، noforwards restrictions را بررسی می‌کند؛ در صورت محدودیت فقط مسیر هشدار رسمی باز می‌شود.
- ارسال از مسیر didSelectDialogs انجام می‌شود تا schedule/notify/paid-message handling و cleanup انتخاب Telegram حفظ شود.
- exact-match و Java compile در CI بعد از commit لازم است.

## مرحلهٔ ۴ — مستندسازی
- فایل تغییر: patch_files/apply_patches.py.
- Checklist، Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، PDF-16 بسته می‌شود. مورد بعدی PDF-17 است: رفع Grid top inset، چیدمان ۴/۵ ستون و List title/preview مطابق تصویر.


## نتیجهٔ اجرای اول CI و اصلاح
- Run 30 (47060962594) در exact-match متوقف شد؛ پچ B4 مربوط به Select All قبلاً یک ردیف بین Copy و Forward وارد کرده بود و anchor PDF-16 آن ردیف را لحاظ نکرده بود.
- anchor اصلاح شد تا Select All حفظ شود و Save to Saved Messages بعد از آن اضافه شود.
- Save to Saved Messages اکنون در خود Saved Messages مخفی می‌شود و فقط برای selection دارای پیام قابل فوروارد ساخته می‌شود.
- اصلاح همراه PDF-17 در Run بعدی اعتبارسنجی می‌شود.


## اصلاح دوم پس از CI
- Run 31 (47061459764) بعد از موفقیت پچ‌های actionMode روی anchor آرگومان openForward متوقف شد؛ upstream در این نقطه قبلاً به‌وسیلهٔ Xtel به XtelForwardSheet تغییر کرده بود.
- anchor جدید، فلگ xtelForwardWithoutQuote را پیش از ساخت XtelForwardSheet قرار می‌دهد؛ مسیر انتخاب فولدر حفظ می‌شود.
- Save to Saved Messages همچنان از didSelectDialogs استفاده می‌کند و در Saved Messages خودش مخفی می‌ماند.
- اصلاح همراه PDF-17 و PDF-18 در Run بعدی اعتبارسنجی می‌شود.


## نتیجهٔ نهایی CI
- Run 32 (47061877975) موفق شد؛ پچ‌های PDF-16، PDF-17 و PDF-18 بدون خطای exact-match اعمال شدند.
- resource/manifest validation موفق و Xtel-patch.zip با شاخه همگام شد.
- Java compile/APK build هنوز انجام نشده است.


## اصلاح مسیر Save to Saved Messages
- بازبینی didSelectDialogs نشان داد که آن مسیر در پایان fragment.finishFragment() را فراخوانی می‌کند؛ ساختن DialogsActivity بدون قرارگرفتن در fragment stack ایمن نبود.
- helper به مسیر مستقیم و رسمی SendMessagesHelper تغییر کرد و قبل از ارسال، ensurePaidMessagesMultiConfirmationTopicKeys را اجرا می‌کند. انتخاب فقط داخل callback تأیید پاک می‌شود.
