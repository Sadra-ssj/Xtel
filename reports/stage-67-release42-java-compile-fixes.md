# Stage 67 — اصلاح خطاهای کامپایل Release 42

**تاریخ:** 2026-12-03  
**مبنای بررسی:** لاگ واقعی Release Build #42 برای هر دو ABI

## علت‌های قطعی

هر دو معماری در `:TMessagesProj:compileReleaseJavaWithJavac` متوقف شدند:
- `ChatActivity.java`: شناسه‌های drawable با نام‌های `msg_folder` و `msg_go` در منابع upstream وجود نداشتند.
- `ChatActivity.java`: مقدار عددی `R.string.XtelAddToFolder` به `setTitle(CharSequence)` داده شده بود.
- `XtelWelcomeView.java`: کلاس QR scanner در پکیج `org.telegram.ui` قرار دارد، نه `org.telegram.ui.Components`؛ بنابراین import لازم بود.

## اصلاحات ثبت‌شده

- در patch generator، دو drawable ناموجود با منابع موجود در همان سورس upstream جایگزین شدند: `msg_pin` و `msg_addcontact`.
- عنوان دیالوگ از طریق `LocaleController.getString(...)` به متن تبدیل شد.
- import صحیح `org.telegram.ui.CameraScanActivity` به `XtelWelcomeView.java` اضافه شد.
- به workflow اعتبارسنجی، preflight اضافه شد تا وجود drawableها، پکیج و API اسکنر QR و استفادهٔ صحیح از رشتهٔ ترجمه‌شده را روی کلون upstream بررسی کند.

## نتیجهٔ CI

**Patch Validation Run #43 با نتیجهٔ success تمام شد.** هر ۸ مرحله موفق بودند؛ از جمله clone سورس upstream، اعمال همهٔ پچ‌ها، preflight نمادهای Java و بررسی XML/launcher resources.

لینک: https://github.com/Sadra-ssj/Xtel/actions/runs/47119837661

## وضعیت نهایی این مرحله

- اصلاحات منبع: ثبت‌شده
- Patch Validation: موفق
- کامپایل واقعی Gradle برای دو ABI: هنوز تأییدنشده
- APK امضاشده: هنوز تولید/تأیید نشده

**نکتهٔ انتشار:** بازبینی workflow نشان داد preflight باید داخل خود Release workflow نیز اجرا شود و job انتشار باید فقط پس از موفقیت هر دو ABI اجرا شود و وجود دقیق هر دو APK را کنترل کند. این تغییر در این مرحله اعمال نشد؛ درخواست ویرایش workflow از ابزار GitHub مسدود شد و امکان اجرای workflow دستی نیز در ابزارهای در دسترس وجود ندارد. بنابراین Release جدیدی اجرا نشده است.
