# stage-60 — مسیر Rich Text/Article در attachment menu (PDF-18)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- تصویر PDF-18 با Rich Article editor رسمی Telegram مطابقت دارد: canvas بلوکی، undo/redo history، افزودن block و منوی بیشتر.
- سورس نشان می‌دهد این صفحه ChatAttachAlertRichLayout است و از مسیر ChatAttachAlert با LAYOUT_TYPE_RICH باز می‌شود.
- دکمهٔ native آن با نام Article در attachment panel وجود دارد، اما نام عمومی آن مسیر را برای کاربر نامشخص می‌کند.

## مرحلهٔ ۲ — کدنویسی پچ
- label دکمه از AttachArticle به XtelRichText تغییر می‌کند؛ متن جدید "Rich Text" است.
- مسیر بازشدن native حفظ می‌شود: دکمهٔ +/Attachment در چت → Rich Text.
- شرط رسمی plainTextEnabled و MessagesController.richEditorAvailable() دست‌نخورده می‌ماند؛ قابلیت server-gated دور زده نمی‌شود.

## مرحلهٔ ۳ — بازبینی خودکار
- هیچ RichEditor دوم یا مسیر ارسال پیام موازی ساخته نمی‌شود.
- RichEditor native همان مدیریت undo/redo، بلوک‌ها، ذخیرهٔ draft و ارسال rich message را حفظ می‌کند.
- Run 32 (47061877975) exact-match پچ و resource/manifest validation را با موفقیت گذراند؛ Java compile/APK build هنوز انجام نشده است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های تغییر: patch_files/apply_patches.py و ChatAttachAlert.java از طریق patch.
- Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، PDF-18 بسته می‌شود. مورد بعدی PDF-19 است: تکمیل منوی سه‌نقطهٔ Chat با Recent Actions، Add Members، Favorites، Add to Folder، First Message، Unmute، Boost و Clear History.
