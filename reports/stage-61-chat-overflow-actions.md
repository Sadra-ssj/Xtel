# stage-61 — تکمیل منوی سه‌نقطهٔ Chat (PDF-19)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- PDF-19 منوی سه‌نقطهٔ چت را با Recent Actions، Add Members، Add to Favorites، Add to Folder، Go to First Message، Unmute، Boost و Clear History نشان می‌دهد.
- upstream از قبل Unmute/Mute، Boost و Clear History را با کنترل permission و وضعیت چت دارد؛ این اکشن‌ها حفظ شدند.
- موارد غایب: Recent Actions، Add Members، Add to Folder، Favorites و First Message.

## مرحلهٔ ۲ — کدنویسی پچ
- Recent Actions فقط برای کانال/گروه بزرگ و کاربر دارای admin rights نمایش داده می‌شود و ChannelAdminLogActivity رسمی را باز می‌کند.
- Add Members فقط در صورت ChatObject.canAddUsers و از طریق ChatUsersActivity.TYPE_USERS/SELECT_TYPE_MEMBERS باز می‌شود.
- Add to Folder یک picker از DialogFilterهای موجود نمایش می‌دهد؛ انتخاب فولدر با alwaysShow/neverShow و FilterCreateActivity.saveFilterToServer در مسیر رسمی ذخیره می‌شود.
- Add to Favorites ابتدا فولدر موجودی با نام‌های Favorites/Favourites/Star/Saved یا معادل فارسی را پیدا می‌کند و همان مسیر افزودن به فولدر را اجرا می‌کند؛ اگر چنین فولدری وجود نداشته باشد، pin native به‌عنوان fallback برگشت‌پذیر اجرا می‌شود.
- Go to First Message از scrollToMessageId(1, ...) استفاده می‌کند.
- Unmute، Boost و Clear History به مسیرهای رسمی قبلی متصل باقی می‌مانند.

## مرحلهٔ ۳ — بازبینی خودکار
- Recent Actions و Add Members بر اساس مجوزها محدود شده‌اند.
- Add to Folder از فهرست فولدرهای حساب جاری استفاده می‌کند و فیلتر default را حذف می‌کند.
- Favorites fallback به pin واضح و برگشت‌پذیر است؛ فولدر Favorites در صورت وجود، مقصد اصلی است.
- Run 33 (47062649943) تمام پچ‌ها را با exact-match اعمال کرد و resource/manifest validation سبز شد؛ Java compile/APK build هنوز انجام نشده است.

## مرحلهٔ ۴ — مستندسازی
- فایل تغییر: patch_files/apply_patches.py.
- Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، PDF-19 بسته می‌شود. مورد بعدی PDF-20 است: بررسی و تکمیل اکشن‌های Share/Copy/Direct Share و تفاوت رفتار برای انواع پیام.
