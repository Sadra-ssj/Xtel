# stage-56 — بازبینی حذف چت و draft محلی/سرور (PDF-14)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: static audit تکمیل؛ runtime sync هنوز نیازمند APK/device test است.

## مرحلهٔ ۱ — تحلیل عمیق
- PDF-14 می‌گوید draft ارسال‌نشده می‌تواند باعث شود چتی که کاربر حذف کرده، چند روز بعد دوباره در فهرست ظاهر شود.
- در upstream، cleanDraft محلی اگر DraftMessage در cache نباشد زود برمی‌گردد؛ بنابراین پاک‌سازی محلی به‌تنهایی برای draft احتمالی سمت سرور کافی نیست.

## مرحلهٔ ۲ — کدنویسی پچ موجود
- در شاخهٔ حذف کامل (onlyHistory == 0)، cleanDraft(did, 0, false) اجرا می‌شود.
- بلافاصله clearDraftOnServer(did) بدون وابستگی به نتیجهٔ cache-local فراخوانی می‌شود.
- clearDraftOnServer یک TL_messages_saveDraft با message خالی و InputPeer معتبر می‌فرستد؛ encrypted dialogs را رد می‌کند.
- XtelChatFolders.removeVisit(currentAccount, did) نیز metadata مرتب‌سازی بر اساس بازدید را پاک می‌کند.

## مرحلهٔ ۳ — بازبینی خودکار
- Run 28 (47059875628) کل patch set را روی clone تازه اعمال کرد و XML/Manifest validation موفق بود.
- مسیر سرور مستقل از وجود draft در cache محلی است؛ در صورت peer نامعتبر، درخواست ارسال نمی‌شود.
- باقی‌مانده: رفتار relogin، reconnect و خطای شبکه باید در APK بررسی شود؛ retry بی‌نهایت اضافه نشد تا از loop و مصرف باتری جلوگیری شود.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های مرتبط: patch_files/apply_patches.py، MessagesController.java و MediaDataController.java.
- Checklist، Backlog و Requirements وضعیت static audit را ثبت کردند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
مورد بعدی PDF-15 است: بازبینی منوی کناری و انطباق سمت بازشدن، انیمیشن و گزینه‌ها با تصویر مرجع.
