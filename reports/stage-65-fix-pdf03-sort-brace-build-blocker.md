# stage-65 — رفع خطای کامپایل PDF-03 در MessagesController

- تاریخ: 2026-12-03
- وضعیت: اصلاح پچ انجام شد؛ CI و Release Build پس از commit لازم است.

## مرحلهٔ ۱ — تحلیل عمیق
- Release Build شمارهٔ 40 برای هر دو ABI در `:TMessagesProj:compileReleaseJavaWithJavac` شکست خورد.
- اولین خطا در `MessagesController.java:20593`، روی `try {` پس از حلقهٔ جمع‌آوری دیالوگ‌ها بود؛ خطاهای `illegal start of type` و `identifier expected` از همان نقطه زنجیره شدند.
- مقایسهٔ patch generator با سورس upstream نشان داد تزریق PDF-03 پس از `XtelChatFolders.sortDialogs(...)` یک `}` اضافه درج می‌کرد و scope متد را زودتر می‌بست.

## مرحلهٔ ۲ — کدنویسی پچ
- در `patch_files/apply_patches.py` فقط همان brace اضافه از replacement مربوط به PDF-03 حذف شد.
- الگوریتم مرتب‌سازی، محل sort و سایر تغییرات مرحلهٔ ۴۷ دست‌نخورده باقی ماندند.

## مرحلهٔ ۳ — بازبینی خودکار
- تشخیص بر اساس اولین خطای compiler و ساختار بلوک جایگزینی انجام شد؛ این اصلاح هنوز تا اجرای Java compiler تأیید نهایی محسوب نمی‌شود.
- Release Build Run 40 هر دو ABI را با خطای یکسان رد کرده بود؛ بنابراین پس از commit، workflow کامل release برای هر دو ABI دوباره اجرا می‌شود.
- Stage 46 نیز جداگانه بررسی شد: Run 16 در exact-match پچ AQUA مربوط به LauncherIconController شکست خورد و Run 39 پیش از کامپایل متوقف شد. Patch Validation Run 37 روی مجموعهٔ فعلی موفق است.

## مرحلهٔ ۴ — مستندسازی
- فایل اصلی تغییر: `patch_files/apply_patches.py`.
- گزارش این triage در `CHECKLIST.md`، `reports/BACKLOG.md` و `docs/Xtel_Requirements_2026-12-03.txt` ثبت شد.
- marker ورک‌فلو release به‌روزرسانی می‌شود تا commit این مرحله، full Release Build را نیز فعال کند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
- پس از نتیجهٔ کامپایل، ممیزی PDF-20 ادامه می‌یابد؛ هیچ موردی صرفاً با patch validation سبز، تکمیل نهایی اعلام نمی‌شود.
