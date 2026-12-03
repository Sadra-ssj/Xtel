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
- Run 36 (47064236459) تمام exact-matchها و resource/manifest validation را سبز کرد؛ Java compile/APK build هنوز انجام نشده است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌های هدف: FileStreamLoadOperation.java و FileLoader.java از طریق apply_patches.py.
- Checklist، Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، ممیزی کامل PDF-20 ادامه می‌یابد: چرخهٔ عمر observerها، request cancellation، تداخل resourceها، permission gates و مسیرهای خطای شبکه.


## نتیجهٔ اجرای اول CI و اصلاح
- Run 34 (47063322384) پیش از اعمال پچ‌ها روی TMessagesProj_App/build.gradle متوقف شد؛ upstream اکنون دو خط ABI filter یکسان دارد، درحالی‌که guard فقط یک مورد انتظار داشت.
- count guard به ۲ تغییر کرد تا هر دو variant به arm64/armeabi-v7a محدود شوند.
- در ممیزی همین مرحله، Save to Saved Messages نیز از DialogsActivity بدون parent fragment به ensurePaidMessagesMultiConfirmationTopicKeys + SendMessagesHelper native تغییر کرد تا finishFragment روی fragment جداشده رخ ندهد.
- Favorites اکنون به‌طور مستقیم به pin native متصل است؛ Xtel Favourites preset نیز از pinned dialogs تغذیه می‌شود.


## نتیجهٔ Run 35 و اصلاح count
- Run 35 (47063822537) پس از اصلاح ABI filter، تا پچ FileStreamLoadOperation پیش رفت و نشان داد upstream پس از B6 فقط یک محل allStreams.remove(document.id, this) دارد.
- guard حذف به count=1 تغییر کرد؛ map declaration و put تا آن مرحله با موفقیت اعمال شده بودند.
- این اصلاح همراه RTL Side Menu و locale-stable search در Run بعدی اعتبارسنجی می‌شود.
