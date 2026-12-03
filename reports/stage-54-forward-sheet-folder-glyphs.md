# stage-54 — Forward sheet folder glyphs و Ghost indicator lifecycle

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- PDF-12 تصویر Plus را با آیکون‌های معنادار فولدرها نشان می‌دهد؛ Forward sheet فعلی برای همهٔ فولدرها یک آیکون عمومی settings_folders داشت.
- PDF-10 می‌خواهد نشان Ghost فقط در زمان فعال‌بودن دیده شود. پیاده‌سازی اولیه آیکون را همیشه با opacity متفاوت نشان می‌داد و بازگشت از Xtel Settings نیز می‌توانست state آن را کهنه نگه دارد.

## مرحلهٔ ۲ — کدنویسی پچ
- XtelForwardSheet اکنون برای هر فولدر از XtelFolderIcons.iconFor(currentAccount, filter) استفاده می‌کند؛ All Chats گلیف اختصاصی خود را دارد.
- رنگ گلیف از کلید خنثی theme گرفته می‌شود تا به رنگ آبی ثابت وابسته نباشد.
- chipها content description و focusability دریافت کردند.
- نشانگر Ghost در action bar هنگام خاموش‌بودن مخفی می‌شود؛ toggle روشن/خاموش آن را نمایش/پنهان می‌کند و onResume وضعیت preference را دوباره اعمال می‌کند.

## مرحلهٔ ۳ — بازبینی خودکار
- folder id و callback انتخاب مقصد تغییری نکرده؛ فقط نمایش و دسترس‌پذیری چیپ‌ها عوض شده است.
- آیکون‌ها از همان جدول glyph تب‌های اصلی استفاده می‌کنند، بنابراین نگاشت معنایی دو بخش diverge نمی‌شود.
- کنترل‌های QUOTE/TEXT/EDIT در تصویر مرجع هنوز باید به منطق واقعی forwarding متصل شوند؛ کنترل غیرفعال/تزئینی اضافه نشده است.
- Run 26 (`47058922087`) تمام پچ‌ها را روی clone تازه اعمال کرد و resource/manifest validation را با موفقیت گذراند. Java compile هنوز انجام نشده است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های تغییر: patch_files/files/XtelForwardSheet.java و patch_files/apply_patches.py.
- Checklist، Backlog و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
PDF-12 هنوز نیمه‌کاره است و در مرحلهٔ بعد کنترل‌های QUOTE/TEXT/EDIT و مسیر مقصد بررسی می‌شود؛ سپس PDF-13 (فشرده‌سازی تب‌های فولدر و عنوان فولدر فعال کنار Xtel) ادامه می‌یابد.
