# stage-35 — رفع خطای effectively-final در `XtelChatsScreen.order()`

تاریخ: ۲۰۲۶-۱۲-۰۴ · شاخه: `main` · حوزه: Priority Zero (بخش ۲ صفحهٔ اصلی — موارد ۴ و ۱۷)

## وضعیت پایه

- آخرین ریلیز سبز: `xtel-49` — ران `47246722308` — کامیت `eea2f2a14e6c3a7455484be57a9288fe7ca3843c`.
- آخرین ران ناموفق: `47369583472` روی `10994a9de40c5cd7f39d3fe9d809aecf487df464`؛ هر دو ABI (`arm64-v8a`، `armeabi-v7a`).
- ران‌های ناموفق پیش از آن: `47301253730` روی `c115f748…` و `47301050709` روی `2907753`.

## خطای واقعی (از لاگ همان ران، خوانده‌شده از `ci/gradle-*-v*.tail.log` در `main`)

```
XtelChatsScreen.java:337: error: local variables referenced from a lambda expression must be final or effectively final
XtelChatsScreen.java:340: error: local variables referenced from a lambda expression must be final or effectively final
> Task :TMessagesProj:compileReleaseJavaWithJavac FAILED
```

هر دو ABI دقیقاً همین چهار خط (دو خط منبع، دو بار در گزارش) را داشتند؛ هیچ خطای دیگری نبود. NDK، حافظه، و پچ‌ها در این ران سالم بودند (`ALL PATCHES APPLIED`).

## ریشه

در `XtelChatsScreen.order()` دو متغیر محلی `mostRecentUnpinnedId` و `mostRecentUnpinnedAt` داخل حلقهٔ `for` مقدار می‌گیرند تا «آخرین چت باز‌شدهٔ غیرپین» پیدا شود؛ بعد از حلقه، لامبدای `Collections.sort(dialogs, (d1, d2) -> …)` از `mostRecentUnpinnedId` استفاده می‌کرد. در جاوا، متغیری که بعد از تعریفش در لامبدا مقدار می‌گیرد (حتی داخل حلقه) effectively final نیست، پس لامبدا نمی‌تواند آن را بخواند. (این کد در `10994a9` با «تصحیح کامپایل اولویت صفر» تازه آمده بود؛ پیش از آن این شاخه در بیلد اجرا نشده بود.)

## رفع

در `patch_files/files/XtelChatsScreen.java`:

1. درست پیش از `try {` و `Collections.sort(...)` یک کپی نهایی گرفته می‌شود:
   `final long recentUnpinnedId = mostRecentUnpinnedId;`
2. هر دو مقایسهٔ داخل لامبدا (همان خطوط ۳۳۷/۳۴۰) از `recentUnpinnedId` استفاده می‌کنند، نه از متغیر حلقه.

`mostRecentUnpinnedAt` فقط داخل حلقه استفاده می‌شود و در لامبدا نیست، پس نیازی به کپی ندارد. منطق مرتب‌سازی (پین‌ها سرجای خود، تازه‌ترین غیرپین زیر آن‌ها، سپس تعداد باز شدن، سپس زمان آخرین باز شدن) حتی یک ذره عوض نمی‌شود.

## بررسی انجام‌شده

- کلون تازهٔ upstream **دقیقاً روی همان کامیت قفل‌شدهٔ ورک‌فلو** (`ac44f6f261e74c46f0775e87860fd06669e61b09`) ساخته شد و پچ‌ها اعمال شدند: `ALL PATCHES APPLIED`.
- پارس `javalang` روی `XtelChatFolders.java` و `XtelChatsScreen.java` در `org/telegram/messenger` → `ok`.
- لامبداهای بقیهٔ فایل‌های `Xtel*.java` بازبینی شدند؛ هیچ‌کدام متغیر محلیِ دوباره‌مقدارگرفته را نمی‌گیرند (`XtelGhostPreview` فقط فیلدهای `messageOwner`، `XtelGridView` فقط `v`، `XtelSideMenu`/`XtelSettingsActivity`/`XtelWelcomeView` فقط پارامتر/فیلد).
- `python3 patch_files/make_zip.py` → `56 entries`؛ `--check` → `up to date: Xtel-patch.zip matches patch_files/ (56 entries)`.

## بررسی‌نشده

- کامپایل واقعی اندروید در این محیط ممکن نیست (SDK/NDK نصب نیست)؛ صحت نهایی فقط از ران Actions همان کامیت قفل‌شده می‌آید.
- تأیید بصری روی گوشی مالک: `not run`.
- تأیید runtime بدون side-effect پیش‌نمایش: `not run, reason: unavailable authenticated test environment`.

## وضعیت موارد ۴ و ۱۷

`partial` — پیاده‌سازی در بیلد است، ولی تا سبزی ران و نصب/تأیید مالک هیچ‌چیز ✅ نمی‌شود. مورد ۱۹ همچنان در صف و شروع‌نشده است.

## نتیجهٔ ران (پس از این گزارش)

- ران `47398321162` روی `c7e62c5` **success** — هر سه job (`Release arm64-v8a`، `Release armeabi-v7a`، `Publish to Releases`).
- ریلیز **`xtel-53`** منتشر شد (۲۰۲۶-۱۲-۰۴T19:33:19Z) با چهار asset:
  `Xtel-arm64-v8a.apk` (۴۵٬۵۰۰٬۵۱۹ بایت)، `Xtel-armeabi-v7a.apk` (۴۵٬۰۳۳٬۵۸۳ بایت)،
  `Xtel-patch.zip` (۲۹۲٬۴۶۴ بایت)، `xtel-release.yml` (۲۰٬۱۶۳ بایت).
- پس خطای effectively-final هیچ خطای دیگری در کامپایل نبود؛ همین ران پایهٔ سبز اولویت صفر است.
- تأیید بصری مالک روی همین APKها: `not run` (بدون نصب روی گوشی).
