# stage-64 — بومی‌سازی جست‌وجوی Forward sheet (PDF-20 audit)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- ممیزی RTL/LTR نشان داد placeholder فیلد جست‌وجوی XtelForwardSheet به‌صورت literal انگلیسی نوشته شده بود؛ layout direction درست بود اما متن قابل ترجمه نبود.

## مرحلهٔ ۲ — کدنویسی پچ
- literal "Send to..." با LocaleController.getString(R.string.XtelSendTo) جایگزین شد.
- resource XtelSendTo به strings.xml اضافه شد؛ جست‌وجوی case-insensitive همچنان از Locale.ROOT استفاده می‌کند.

## مرحلهٔ ۳ — بازبینی خودکار
- فقط متن placeholder تغییر می‌کند؛ فیلتر، selection و مسیر فوروارد دست‌نخورده‌اند.
- exact-match و resource validation در CI لازم است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌ها: patch_files/files/XtelForwardSheet.java و patch_files/apply_patches.py.
- Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
PDF-20 ادامه می‌یابد: بررسی کامل چرخهٔ عمر، RTL، permission و regression در تمام ۲۰ مورد.
