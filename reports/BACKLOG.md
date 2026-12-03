# Xtel — صف اجرایی بر اساس PDF مرجع ۲۰ موردی

**مرجع واحد:** `docs/Xtel_Requirements_2026-12-03.txt` و PDF اصلی ۱۸ صفحه‌ای کاربر. سند قدیمی ۱۸‌درخواستی و چک‌لیست تاریخی ۲۴‌ردیفی محدودهٔ جداگانه نیستند؛ تمام کارها باید به یکی از PDF-01 تا PDF-20 نگاشت شوند.

## ترتیب ادامهٔ کار

| اولویت | مورد PDF | کار | شرط عبور |
|---:|---:|---|---|
| ۱ | ۰۲ و ۱۹ | پس از سبزشدن Patch Validation #43، تکمیل Release gate: اجرای preflight داخل workflow انتشار، انتشار فقط در صورت موفقیت هر دو job معماری و الزام وجود هر دو APK؛ سپس اجرای Release | Java compile برای هر دو ABI، وجود دقیق دو APK، package ID صحیح، zipalign، امضا و apksigner verify؛ سپس انتشار Release |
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

Patch Validation Run #43 سبز شده است، اما Release pipeline هنوز gate امن انتشار ندارد. ممیزی Stage 68 نشان داد:
- Job انتشار با `if: !cancelled()` می‌تواند پس از شکست یک ABI اجرا شود.
- شرط فعلی انتشار فقط حداقل یک APK را الزام می‌کند.
- fallback جمع‌آوری APK معماری واقعی فایل را اثبات نمی‌کند.
- Preflight Java موفق Run #43 هنوز در Release workflow اجرا نمی‌شود.
- کلید امضا و اعتبارنامهٔ ثابت آن از تاریخچهٔ Git بازیابی می‌شوند؛ این ریسک امنیتی باید با برنامهٔ مهاجرت و تأیید مالک رسیدگی شود.

**گام بعدی:** اصلاح Release workflow با gate موفقیت هر دو ABI، preflight یکسان، بررسی معماری واقعی APK و کنترل artifactها؛ سپس اجرای Release واقعی. هیچ‌یک از این اصلاحات workflow در این مرحله اعمال نشده است، زیرا نوشتن فایل workflow توسط اتصال GitHub مسدود شد. کلید امضا نیز بدون تأیید مالک تغییر داده نمی‌شود.


Release Run 41 هر دو ABI را در `DialogsActivity.java:13939` به‌علت درج `\\\"` به‌جای کوتیشن عادی Java متوقف کرد. خطای قبلی PDF-03 در `MessagesController.java` در این اجرا تکرار نشد؛ پس اصلاح brace مرحلهٔ ۶۵ از مانع قبلی عبور کرده، اما بیلد کامل هنوز تأیید نشده است. اولویت فعلی اصلاح مولد پچ Proxy و اجرای مجدد validation و release است. تا تولید و verify هر دو APK، هیچ نسخه‌ای نهایی محسوب نمی‌شود.
