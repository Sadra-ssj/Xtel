# stage-63 — اصلاح RTL/LTR منوی کناری و جست‌وجوی Forward (PDF-20 audit)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- ممیزی PDF-20 نشان داد XtelSideMenu پنل را عمداً از سمت چپ باز می‌کند، مطابق PDF؛ اما avatar، عنوان، شماره/username و آیکون ردیف‌ها با Gravity.LEFT ثابت شده بودند و در RTL راست‌چین نمی‌شدند.
- جست‌وجوی نام فولدر در XtelForwardSheet از String.toLowerCase() با default locale استفاده می‌کرد و در localeهایی مانند ترکی می‌توانست تطبیق حروف را تغییر دهد.

## مرحلهٔ ۲ — کدنویسی پچ
- پنل Side Menu همچنان از چپ باز می‌شود؛ در RTL avatar و متن پروفایل به راست منتقل و متن ردیف‌ها راست‌چین می‌شوند.
- آیکون‌های ردیف در RTL به سمت راست پنل می‌روند؛ marginهای دو طرف آینه می‌شوند.
- ردیف‌ها در RTL از راست وارد می‌شوند، بدون تغییر جهت بازشدن خود پنل.
- ForwardSheet search query و folder name از Locale.ROOT برای case-insensitive matching استفاده می‌کنند.

## مرحلهٔ ۳ — بازبینی خودکار
- تغییرات فقط presentation هستند؛ factoryهای Fragment، permission و routeهای منو دست‌نخورده‌اند.
- پنل طبق PDF از سمت چپ باقی می‌ماند و فقط محتوای داخلی با RTL تطبیق می‌یابد.
- Run 36 (47064236459) exact-match و resource/manifest validation را سبز کرد؛ Java compile و screenshot review هنوز لازم است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌ها: patch_files/files/XtelSideMenu.java و patch_files/files/XtelForwardSheet.java.
- Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، PDF-20 static audit ادامه می‌یابد: review کامل race/cancel در B6، memory lifecycle، permission guards و cross-feature regressions.
