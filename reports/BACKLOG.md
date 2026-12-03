# Xtel — صف اجرایی بر اساس PDF مرجع ۲۰ موردی

**مرجع واحد:** `docs/Xtel_Requirements_2026-12-03.txt` و PDF اصلی ۱۸ صفحه‌ای کاربر. سند قدیمی ۱۸‌درخواستی و چک‌لیست تاریخی ۲۴‌ردیفی محدودهٔ جداگانه نیستند؛ تمام کارها باید به یکی از PDF-01 تا PDF-20 نگاشت شوند.

## ترتیب ادامهٔ کار

| اولویت | مورد PDF | کار | شرط عبور |
|---:|---:|---|---|
| ۱ | ۰۳ | تثبیت اصلاح brace مرحلهٔ ۶۵ در patch generator و اجرای Patch Validation + Release Build برای هر دو ABI | هر دو ABI کامپایل، امضا و verify شوند؛ هیچ خطای Java باقی نماند |
| ۲ | ۰۱–۰۲ | تثبیت icon generator، تم‌های Gold/Bronze/Purple، splash، QR و رنگ‌های ورود | exact-match validation، build و بررسی بصری روی دستگاه |
| ۳ | ۰۴ و ۱۷ | یکپارچه‌سازی List/Grid/Ghost: clipping، ۴/۵ ستون، List title center و preview پنج پیام، Grid preview تا ۲۰ پیام | تست عدم read receipt در preview و صحت بازشدن چت برای Seen نهایی |
| ۴ | ۰۵ و ۱۶ | تکمیل منوی پیام و نوار Select با اکشن‌های غیرتکراری | تست تک‌پیام/چندپیام، forward، copy و Saved Messages |
| ۵ | ۰۶ و ۱۰–۱۳ | یکپارچه‌سازی Xtel Settings، نوار بالا، Ghost/Proxy، Search، Forward sheet و folder tabs | persistence و رفتار UI در RTL/LTR و اندازه‌های مختلف |
| ۶ | ۰۷–۰۸ | بازبینی Full-width و رگرسیون‌های UI/UX | تست متن/مدیا/لینک، نسبت تصویر، جهت متن و نبود حذف قابلیت رسمی |
| ۷ | ۱۴–۱۵ | رگرسیون Draft و تکمیل منوی کناری | حذف چت پس از restart برنگردد؛ منو و انیمیشن درست کار کنند |
| ۸ | ۱۸–۱۹ | تحلیل حالت تعاملی Plus و تکمیل Chat overflow | مسیر فعال‌سازی مستند و تمام اکشن‌های مرجع تست شوند |
| ۹ | ۲۰ | ممیزی جامع در برابر Telegram upstream | گزارش اختلافات، اصلاح رگرسیون‌ها و Release Build نهایی |

## قواعد فنی غیرقابل‌چشم‌پوشی

1. تمام تغییرات فقط از مسیر `patch_files/` و مولد پچ انجام شوند؛ سورس upstream داخل runner یا clone محلی به‌صورت دستی و خارج از patch generator تغییر نکند.
2. بعد از هر تغییر، `python3 patch_files/make_zip.py --check` باید `up to date` بدهد؛ اگر stale بود ZIP بازسازی و دوباره بررسی شود.
3. `apply_patches.py` باید روی clone تازهٔ upstream اجرا شود و exact-match guardها بدون خطا عبور کنند.
4. Patch Validation و Release Build دو gate جدا هستند. سبزشدن اولی، مجوز اعلام APK موفق نیست.
5. Release باید برای `arm64-v8a` و `armeabi-v7a` کامپایل، zipalign، sign و apksigner verify شود.
6. تست‌های مرتبط با read receipts، Draft، Proxy، فولدرها و تغییر آیکون باید در گزارش مرحله ثبت شوند.
7. هر مرحله باید شمارهٔ PDF دقیق داشته باشد؛ شماره‌های قدیمی ۱۹ تا ۲۴ یا ۲۵+ برای محدودهٔ جدید استفاده نشوند.
8. Play Protect (PDF-09) محدودیت پلتفرم است؛ تلاش برای دورزدن آن از داخل اپ انجام نشود.

## مانع فعلی

Stage 47 / Release Run 40 در کامپایل Java هر دو ABI شکست خورده است. گزارش Stage 65 می‌گوید brace اضافی در درج PDF-03 حذف شده؛ اولویت اول، اثبات این اصلاح با یک Release Build تازه است. تا آن زمان هیچ APK جدیدی «نهایی» اعلام نمی‌شود.
