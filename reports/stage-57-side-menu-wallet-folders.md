# stage-57 — تکمیل ردیف‌های Side Menu (PDF-15)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- تصویر PDF-10/15 منوی کناری را از سمت چپ با پروفایل، Wallet، New Group، New Channel، Contacts، Chat Folders، Saved Messages، Calls و Settings نشان می‌دهد.
- XtelSideMenu از قبل از چپ باز می‌شد و پنل گرد، scrim، انیمیشن ورود ردیف‌ها، Back handling و مسیرهای اصلی را داشت؛ اما Wallet و عنوان دقیق Chat Folders در آن نبود.

## مرحلهٔ ۲ — کدنویسی پچ
- ردیف Wallet فقط وقتی MessagesController.config.walletAvailable فعال باشد ساخته می‌شود و به WalletActivity رسمی Telegram می‌رود.
- ردیف Filters به string اختصاصی XtelChatFoldersMenu با عنوان Chat Folders تغییر کرد.
- باقی ردیف‌ها و مسیرهای Fragment دست‌نخورده باقی ماندند.

## مرحلهٔ ۳ — بازبینی خودکار
- Wallet در حالت unavailable نمایش داده نمی‌شود؛ مسیر Wallet با موتور و Fragment رسمی Telegram است.
- پنل همچنان از چپ باز می‌شود؛ close/back/scrim و انیمیشن قبلی حفظ شده‌اند.
- exact-match و XML resource validation در CI بعد از commit لازم است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌ها: patch_files/files/XtelSideMenu.java، patch_files/apply_patches.py و strings.xml.
- Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، PDF-15 بسته می‌شود. مورد بعدی PDF-16 است: بازبینی اکشن‌بار Select و اضافه‌کردن اکشن‌های غیرتکراری مرجع.
