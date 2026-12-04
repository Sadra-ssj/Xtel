# stage-36 — اولویت صفر بخش ۲: سبک لیست Xtel (مورد ۴)

تاریخ: ۲۰۲۶-۱۲-۰۴ · شاخه: `main` · حوزه: Priority Zero (موارد ۴ و ۱۷ — صفحهٔ اصلی چت‌ها، بخش ۲)

## وضعیت پایه

- آخرین ریلیز سبز: **`xtel-53`** — ران `47398321162` روی `c7e62c5` (هر سه job success).
- `xtel-49` (ران `47246722308` روی `eea2f2a`) ریلیز سبز پیش از آن بود.
- کامپایل اندروید در این محیط ممکن نیست؛ تنها سنجهٔ واقعی ران Actions روی همان کامیت قفل‌شده است.

## چه چیزی ساخته شد

سبک لیست Xtel در ردیف‌های خود صفحهٔ چت‌ها (`DialogCell`)، یک مقدار مشترک برای همهٔ فولدرها:

1. **بدون پیام آخر:** خط snippet (متن پیام و نام فرستنده) در سبک لیست کشیده نمی‌شود
   (`messageLayout` و `messageNameLayout` با `XtelChatsScreen.listStyleOn` نگه داشته می‌شوند).
2. **عنوان وسط ردیف:** `nameTop` در سبک لیست از مرکز ارتفاع ردیف حساب می‌شود، نه از بالای آن.
3. **ساعت/تیک/ساعت‌شنی حفظ می‌شود:** همان مسیر تلگرام، فقط ۲۸dp به داخل جابه‌جا می‌شود تا نوار
   انتهایی ردیف مال آیکون چشم باشد (`timeLeft +=/-= dp(20+8)`).
4. **بج نخوانده حفظ می‌شود:** همان بج تلگرام و همان انیمیشن؛ فقط ۲۸dp به داخل می‌رود
   (`countLeft` برای LTR و RTL). شمارنده/منشن/ری‌اکشن دست‌نخورده است.
5. **آیکون چشم ۲۰dp جدا:** `XtelPreviewGlyph` در نوار ۲۰dp انتهای ردیف، وسط ارتفاع ردیف
   (`LIST_EYE_DP`)، با ۱۴dp حاشیه از لبه. عرض عنوان ۲۸dp کم می‌شود، پس عنوان هیچ‌وقت روی چشم نمی‌افتد.
6. **لمس چشم چت را باز نمی‌کند:** `xtelHitPreview(x, y)` + شاخهٔ تازه در `setOnItemClickListener`
   پیش از باز کردن چت؛ همان الگوی بج نخوانده. لمس بقیهٔ ردیف مثل قبل چت را باز می‌کند
   (و در Ghost Mode مثل قبل رفتار می‌کند).
7. **پیش‌نمایش ۵ پیام:** `XtelChatsScreen.LIST_PREVIEW_MESSAGES = 5` به `XtelGhostPreview` می‌رود؛
   گرید همان ۲۰ پیام خودش را دارد (`xtelPreviewDialog(..., 20)`).
8. **پیش‌نمایش بدون نخوانده هم کار می‌کند:** چشم به بج/نخوانده وابسته نیست و همیشه کشیده می‌شود.
9. **پیش‌نمایش خواندنی است:** `XtelGhostPreview` از کش محلی می‌خواند (`fromCache=true`)، تیک/Seen
   نمی‌فرستد، unread را صفر نمی‌کند، mention/reaction را پاک نمی‌کند و مدیا را played نمی‌کند.

سوییچ سبک لیست `xtel_list_style` است و پیش‌فرضش روشن (`XtelChatsScreen.listStyleOn/setListStyleOn`).

## بررسی انجام‌شده

- کلون تازهٔ upstream روی **همان کامیت قفل‌شدهٔ ورک‌فلو** (`ac44f6f261e74c46f0775e87860fd06669e61b09`) و
  اعمال پچ‌ها: `ALL PATCHES APPLIED`.
- `javalang` روی `DialogCell.java`، `DialogsActivity.java`، `XtelChatsScreen.java` → `ok`.
- `python3 patch_files/make_zip.py` + `--check` → همگام (`Xtel-patch.zip`).

## بررسی‌نشده

- کامپایل واقعی اندروید/گریدل در این محیط ممکن نیست (SDK/NDK نصب نیست)؛ نتیجه فقط از ران Actions.
- تأیید بصری روی گوشی مالک: `not run` (دسترسی به گوشی نیست).
- تأیید runtime بدون side-effect پیش‌نمایش: `not run, reason: unavailable authenticated test environment`.

## وضعیت مورد ۴/۱۷

`partial` / `build verified pending the run` — بعد از سبزی ران و نصب APK توسط مالک، حداکثر می‌تواند
`build verified · awaiting owner visual approval` شود. هیچ‌چیز ✅ نمی‌شود. مورد ۱۹ شروع نشده است.

## نتیجهٔ ران (پس از این گزارش)

- ران `47411901500` روی `e823b1f` **success** — `Release arm64-v8a`، `Release armeabi-v7a`، `Publish to Releases`.
- ریلیز **`xtel-54`** (۲۰۲۶-۱۲-۰۴T21:12:12Z) با `Xtel-arm64-v8a.apk` (۴۵٬۵۰۰٬۵۱۹ بایت)،
  `Xtel-armeabi-v7a.apk` (۴۵٬۰۳۳٬۵۸۳ بایت)، `Xtel-patch.zip` و `xtel-release.yml`.
- پس سبک لیست Xtel، کامپایل هر دو ABI سبز است؛ **تأیید بصری مالک روی گوشی: `not run`**
  (بدون نصب). پس وضعیت موارد ۴/۱۷: `build verified`، نه بیشتر.
- ران `47411901500` آخرین ران این مخزن است؛ هیچ ران ناموفقی باز نمانده.
