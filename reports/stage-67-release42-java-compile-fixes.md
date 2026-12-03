# Stage 67 — اصلاح خطاهای کامپایل Release 42

**تاریخ:** 2026-12-03  
**مبنای بررسی:** لاگ واقعی Release Build #42 برای هر دو ABI

## علت‌های قطعی

هر دو معماری در `:TMessagesProj:compileReleaseJavaWithJavac` متوقف شدند:
- `ChatActivity.java`: شناسه‌های drawable با نام‌های `msg_folder` و `msg_go` در منابع upstream وجود نداشتند.
- `ChatActivity.java`: مقدار عددی `R.string.XtelAddToFolder` به `setTitle(CharSequence)` داده شده بود.
- `XtelWelcomeView.java`: کلاس QR scanner در پکیج `org.telegram.ui` قرار دارد، نه `org.telegram.ui.Components`؛ بنابراین import لازم بود.

## اصلاحات ثبت‌شده

- در patch generator، دو drawable ناموجود با منابعی که در همان سورس upstream استفاده می‌شوند جایگزین شدند: `msg_pin` و `msg_addcontact`.
- عنوان دیالوگ از طریق `LocaleController.getString(...)` به متن تبدیل شد.
- import صحیح `org.telegram.ui.CameraScanActivity` به `XtelWelcomeView.java` اضافه شد. امضای `showAsSheet(Activity, boolean, int, CameraScanActivityDelegate)` با سورس upstream بررسی شد.
- به workflow اعتبارسنجی، preflight اضافه شد تا وجود drawableها، پکیج و API اسکنر QR و استفادهٔ صحیح از رشتهٔ ترجمه‌شده را روی کلون upstream بررسی کند.

## وضعیت

**اصلاح منبع ثبت شده؛ اعتبارسنجی CI در انتظار نتیجه است.** این مرحله هنوز به‌معنای موفقیت کامپایل Java یا تولید APK نیست. Release جدید اجرا نشده است.
