# stage-26 — B10 (مورد ۶): «Message details» در منوی پیام، از Plus Messenger

- **تاریخ:** ۲۰۲۶-۱۲-۰۲
- **موارد چک‌لیست:** ۶ (و ۷ و ۱۰ دست‌نخورده)
- **صف:** B10، بعد از سبز شدن بیلد `#28` / ریلیز `xtel-28`

## هدف

مورد ۶ می‌گوید گزینه‌های منوی پیام از Plus Messenger اضافه شود، فقط مواردی که در تلگرام
اصلی نیستند (بدون تکرار — بند ۱۰). صف قبلاً این را «منتظر تصویر مرجع Plus» گذاشته بود؛ تصویر
مرجع در دست نیست، پس بر اساس فهرست رسمی قابلیت‌های Plus در Play Store پیش رفتیم:
«Forward messages without quoting. Edit message/caption before forwarding.» و
«Show download progress» و مهم‌تر از همه «Message details». تلگرام اندروید ۱۳.۴.۰ هیچ رشتهٔ
`MessageDetails`/`ViewDetails` ندارد؛ فقط `OPTION_VIEW_STATISTICS` را دارد که شیت آمار را
**فقط برای ادمین** باز می‌کند. پس «Message details» واقعاً در تلگرام اصلی نیست و شرط «بدون
تکرار» را رعایت می‌کند.

## پچ

- `patch_files/files/apply_patches.py` بند ۱۹ (B10):
  - `strings.xml`: پنج رشتهٔ تازه — `XtelMessageDetails` («Message details»)،
    `XtelMessageDetailsViews` («Views: %1$s»)، `XtelMessageDetailsForwards` («Forwards: %1$s»)،
    `XtelMessageDetailsComments` («Comments: %1$s»)، `XtelMessageDetailsEmpty`.
  - `ChatActivity`:
    - `OPTION_XTEL_MESSAGE_DETAILS = 120` (اولین شناسهٔ آزاد بعد از ۱۱۹).
    - `fillMessageMenu`: یک آیتم تازه برای هر **پیام کانال** که از قبل شمارنده دارد
      (بازدید/فوروارد/کامنت)، با آیکون `msg_info`، فقط در `MODE_DEFAULT` و نه برای
      پیام‌های اسپانسر/در حال ارسال. شمارنده‌ها از همان `MessageObject` لیست خوانده
      می‌شوند، پس بازکردن منو **هیچ درخواستی** به سرور نمی‌فرستد و مجوز تازه‌ای نمی‌خواهد.
    - `processSelectedOption`: `case OPTION_XTEL_MESSAGE_DETAILS` → `showXtelMessageDetails`.
    - متد تازهٔ `showXtelMessageDetails`: دیالوگ کوچک با عنوان «Message details» و
      خط‌های Views/Forwards/Comments؛ اگر شمارنده‌ای صفر بود نوشته می‌شود «No views or
      forwards yet.»؛ دکمهٔ OK. هیچ کلید ریسورس تلگرام عوض نشد.
- عمداً «Forward without quoting»/«Edit before forwarding» پیاده **نشد**: هر دو به مسیر
  فوروارد/ادیتور وابسته‌اند و بدون تصویر مرجع Plus، تغییر کورکورانه در آن مسیر ریسک
  شکستن فوروارد را دارد؛ در گزارش به‌عنوان کار بعدی B10 ثبت شد.

## بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازهٔ ۱۳.۴.۰ (`378037a`)
  → **ALL PATCHES APPLIED** (۵۴ ورودی، هیچ رشتهٔ گم‌شده‌ای نبود).
- `javalang.parse` روی `ChatActivity.java` → **parse ok**.
- `xml.etree` روی `strings.xml` → **xml ok**.
- بررسی امضاها با سورس ۱۳.۴.۰: `MessageObject.isSending()` (خط ۱۰۵۳۹)،
  `MessageObject.isSponsored()` (خط ۴۴۷۱)، `MessageObject.getRepliesCount()` (خط ۱۱۹۸۳)،
  `TLRPC.TL_message.views`/`forwards` (خط ۱۰۳۶۸–۱۰۳۶۹)،
  `LocaleController.formatString(int res, Object... args)` (خط ۱۶۴۳)،
  `AlertDialog.Builder(Context, ResourcesProvider)` (همان الگوی دیالوگ‌های همین فایل) — همه موجود.
- شناسهٔ ۱۲۰ آزاد است (آخرین شناسه ۱۱۹ بود).
- زیپ: `python3 patch_files/make_zip.py` و `--check` انجام شد.

## باقی‌مانده

- **تأیید بصری** روی APK تازه: آیتم «Message details» در منوی یک پیام کانال، سه خط شمارنده،
  و نبودنش روی پیام شخصی/گروه (تأییدنشده).
- کار بعدی B10 (اختیاری، نیازمند تصویر مرجع Plus): «Forward without quoting» و
  «Edit before forwarding».
- آیتم بعدی صف: **B6** (مورد ۸، کنسل دانلود ویدئو).
