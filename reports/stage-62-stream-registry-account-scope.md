# stage-62 — account-scope کردن streaming registry (PDF-20 audit)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- FileStreamLoadOperation.allStreams یک map استاتیک و سراسری با کلید documentId بود.
- یک فایل/مدیای مشترک که هم‌زمان از دو اکانت باز شود، می‌تواند stream اکانت اول را با stream اکانت دوم overwrite کند؛ cancelStreamDownload(account, documentId) با account check به‌تنهایی این collision را حل نمی‌کند.

## مرحلهٔ ۲ — کدنویسی پچ
- کلید map به String ترکیبی account + ":" + documentId تغییر می‌کند.
- helperهای streamKey(account, documentId) و getStream(account, documentId) اضافه می‌شوند.
- ثبت، حذف شرطی، cancel و lookup استریم account-scoped می‌شوند.
- FileLoader به جای دسترسی مستقیم به allStreams، getStream(currentAccount, documentId) را صدا می‌زند.

## مرحلهٔ ۳ — بازبینی خودکار
- کلید رشته‌ای برای تمام ترکیب‌های account/document یکتا است و از collision در دو حساب جلوگیری می‌کند.
- remove همچنان conditional است و فقط همان instance حذف می‌شود.
- تعداد حذف‌های upstream یک مورد است؛ exact-match guard با count=1 تنظیم شده است.
- patch validation و Java compile در CI بعد از commit لازم است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های هدف: FileStreamLoadOperation.java و FileLoader.java از طریق apply_patches.py.
- Checklist، Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، ممیزی کامل PDF-20 ادامه می‌یابد: چرخهٔ عمر observerها، request cancellation، تداخل resourceها، permission gates و مسیرهای خطای شبکه.
