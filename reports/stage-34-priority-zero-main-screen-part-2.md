# Priority Zero — Main chats screen, part 2 (planning correction)

تاریخ: ۲۰۲۶-۱۲-۰۴ · شاخه: `main`

## وضعیت مبنا

- آخرین ریلیز سبز: `xtel-49`
- آخرین ران موفق: `47246722308`
- کامیت ریلیز موفق: `eea2f2a14e6c3a7455484be57a9288fe7ca3843c`
- آخرین ران ناموفق: `47301253730`
- کامیت ران ناموفق: `c115f748404b5a05d9d4db339079f342ead7019e`
- نتیجه: هر دو ABI یعنی `arm64-v8a` و `armeabi-v7a` در کامپایل جاوا شکست خوردند.

## تشخیص قطعی از لاگ همان ران

1. `ChatActivity.java:3960`: فراخوانی `createSimpleBulletin(int,String)` در scope کلاس وجود ندارد.
2. `XtelGridView.java:97`: مرجع `XtelChatFolders.gridColumns(currentAccount)` حل نمی‌شود؛ import کلاس در فایل موجود نیست.

هر دو job روی `:TMessagesProj:compileReleaseJavaWithJavac` شکست خورده‌اند. داده‌های انتهای job کمبود منابع را تأیید نمی‌کنند: حدود ۱۴GiB حافظهٔ قابل‌دسترس و ۸۶GiB فضای خالی ثبت شده است.

## دامنهٔ قفل‌شده

فقط PDF موارد **۴ و ۱۷ — Main chats screen, part 2**:

- List view: حذف snippet، مرکز عمودی عنوان، ساعت و unread badge تلگرام، eye preview مستقل، ۵ پیام قابل‌دسترسی، بدون side effect خواندن/پخش.
- Grid view: چهار/پنج ستون با عرض واقعی و ترجیح کاربر، آواتار مربعی با radius هدف ۱۴dp، نام تک‌خطی ۱۲sp، badge و preview مستقل، رفع clipping از parent/insets.
- `XtelGhostPreview`: سقف ورودی caller برابر ۵ برای list و ۲۰ برای grid؛ مسیر فقط‌خواندنی.

**ممنوع در این مرحله:** PDF مورد ۱۹، آیکون، drawer/settings، splash/theme و سایر مراحل.

## وضعیت فعلی

- برنامه‌ریزی و اسناد وضعیت تصحیح می‌شوند؛ هیچ PDF item به‌خاطر وجود کد یا build موفق، done تلقی نمی‌شود.
- موارد ۴ و ۱۷: `partial` تا پایان پیاده‌سازی و اعتبارسنجی.
- `awaiting owner visual approval` فقط پس از build سبز و نصب APKها توسط مالک ثبت می‌شود؛ در حال حاضر این شرط محقق نشده.
- Runtime network verification: `not run, reason: unavailable authenticated test environment`.

## گام‌های اجرایی بعدی

1. رفع فقط دو خطای کامپایل بالا در patch architecture.
2. اجرای `apply_patches.py` روی کلون تازهٔ upstream ثابت و بررسی `ALL PATCHES APPLIED`.
3. اجرای `make_zip.py` و `make_zip.py --check`.
4. ممیزی/اصلاح فقط list/grid/preview مطابق موارد ۴ و ۱۷.
5. تغییر فقط build marker خواسته‌شده، push، پایش همان run و بررسی release/APKهای هر دو ABI.
