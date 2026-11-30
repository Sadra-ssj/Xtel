# stage-15 — تأیید کامپایل کد stage-12 (بدون Actions)

- تاریخ: 2026-11-30
- کامیت مبنا: `76c531d` (کد stage-12 در `74009f5`)
- هدف: پاسخ به «آخرین بیلد خطا داده و کامل نشده» بدون دسترسی به Actions؛ اگر ایراد کامپایلی در کد
  هست، همین‌جا پیدا شود، نه در ران ۲ ساعتهٔ ورک‌فلو.

## چرا این کار لازم شد

مرحلهٔ ۱۳ نشان داد در بازهٔ ۲۳:۵۱ تا ۰۳:۰۸ هیچ ران قابل‌مشاهده‌ای از Actions اجرا نشد. مرحلهٔ ۱۴ کانال
`main/ci` را ساخت، ولی آن کانال فقط **پایان** هر job را می‌نویسد و jobهای بیلد تجربهٔ قبلی (stage-09)
حدود ۲ ساعت طول کشیدند. پس تا حدود ۱۳:۲۰ UTC هیچ فایلی در `ci/` نمی‌آید — نه به‌خاطر خطا، بلکه به‌خاطر
زمان اجرا. برای اینکه این انتظار بی‌فایده نباشد، یک زنجیرهٔ کامپایل محلی ساخته شد.

## ابزار محلی (در `/tmp`، خارج از مخزن)

| قطعه | نسخه/مسیر |
|------|-----------|
| JDK | 17 (`/tmp/jdk`) |
| Android SDK | platform-36 + build-tools 36.0.0 (`/tmp/sdk`) |
| Gradle | 8.13 (wrapper خود پروژه) |
| سورس | کلون کامل `DrKLO/Telegram` روی `5fc363d` + ساب‌ماژول‌های `media` و `jlatexmath` |
| پچ | `python3 patch_files/apply_patches.py` → **ALL PATCHES APPLIED** (۲۹ بند) |

نکته: `/tmp` بخشی از چک‌پوینت نیست؛ این زنجیره با هر ری‌استارت باید از نو ساخته شود.

## خطای اول (ثبت می‌شود تا تکرار نشود)

اولین تلاش با `:TMessagesProj:compileAfatReleaseJavaWithJavac` اجرا شد و شکست:

```
Cannot locate tasks that match ':TMessagesProj:compileAfatReleaseJavaWithJavac'
as task '...' not found in project ':TMessagesProj'.
```

علت: flavor‌ها (`afat`/`fat`) روی ماژول **`TMessagesProj_App`** تعریف شده‌اند (`flavorDimensions "minApi"`)
و ماژول کتابخانه `TMessagesProj` فقط build type دارد. نام درست:
`:TMessagesProj:compileReleaseJavaWithJavac`.

## بررسی ۱ — کامپایل جاوا (کد اصلی، همان‌جا که پچ شده)

```
:TMessagesProj:compileReleaseJavaWithJavac   →  BUILD SUCCESSFUL in 1m 52s   (12:28 UTC)
```

- ۱۳۷ task، بدون هیچ خطای `error:` در لاگ.
- شاهد اینکه پچ‌ها واقعاً کامپایل شده‌اند (فایل‌های کلاس تازه، ساعت ۱۲:۲۴):
  - `TMessagesProj/build/intermediates/javac/release/compileReleaseJavaWithJavac/classes/org/telegram/ui/Components/XtelStatusDrawable.class`
  - `.../org/telegram/ui/ActionBar/Theme.class` (شامل `xtelPinkifyBlueAccents`)
- کلاس‌های تغییریافتهٔ stage-12 (`DialogsActivity`، `ActionBar`، `XtelSideMenu`، `DialogsAdapter`,
  `SettingsActivity`، `XtelSettingsActivity`) در همین ماژول‌اند، پس همه در همین اجرا کامپایل شدند.

## بررسی ۲ — لینک منابع اپ (aapt2)

```
:TMessagesProj_App:processAfatReleaseResources  →  BUILD SUCCESSFUL in 4m 02s   (12:37 UTC)
```

- ۵۷ task اجرا شد؛ یعنی `aapt2 link` روی منابع واقعی اپ انجام شد، نه کش.
- این مرحله همهٔ ارجاع‌های `@drawable/xtel_*`، `@string/Xtel*`، `@mipmap/ic_launcher_round`،
  `@string/AppName` و کلیدهای تم (`key_actionBarDefaultSelector` و…) را در بستهٔ اپ بررسی می‌کند؛
  اگر یکی نبود، لینک با خطا می‌ایستاد.

## بررسی ۳ — کامپایل ماژول اپ (ارجاعات `R` و API بین اپ و کتابخانه)

```
:TMessagesProj_App:compileAfatReleaseJavaWithJavac  →  BUILD SUCCESSFUL in 32s   (12:45 UTC)
```

۱۹۷ task (۵ اجرا، ۱۹۲ up-to-date چون کتابخانه از قبل ساخته شده بود)؛ بدون خطای `error:`.
با این، هر سه لایهٔ کامپایلی که کد پچ‌شده در آن دخالت دارد سبز است: کتابخانه، منابع اپ، و خودِ اپ.

## این بررسی چه چیزی را ثابت می‌کند و چه چیزی را نه

**ثابت می‌کند:** کد جاوای پچ‌شده و منابع تازهٔ stage-12 در variant `release` کامپایل و لینک می‌شوند
(و ماژول اپ هم با همین کتابخانه کامپایل می‌شود)؛
هیچ خطای API/ریسورس در کد نداریم. یعنی اگر ران ورک‌فلو خطا بدهد، علتش کد stage-12 نیست.

**ثابت نمی‌کند:** ساخت APK. `assembleAfatRelease` به NDK برای کتابخانه‌های نیتیو (opus، ffmpeg، tgnet و…)
نیاز دارد و NDK در این محیط نیست؛ امضا هم روی CI انجام می‌شود. پس «APK ساخته شد» فقط با آرتیفکت
همان ران تأیید می‌شود.

## وضعیت کانال CI

در ۱۲:۴۰ UTC هنوز `ci/` در `main` نیست. با توجه به مدت jobها (~۲ ساعت در stage-09) این طبیعی است و
به‌تنهایی «خطا» معنا نمی‌دهد. نتیجه در `reports/stage-14-ci-log-mirror.md` بخش «نتیجهٔ بیلد» ثبت می‌شود.

## باقی‌مانده

1. خواندن `ci/status-*.txt` و `ci/gradle-*.tail.log` بعد از پایان jobها، و رفع خطا اگر بود.
2. تأیید آرتیفکت APK (نام، حجم، ABI).
3. سپس بستن موارد 🟡 که «منتظر بیلد» بودند (۲، ۱۳) و شروع صف: B5 → B8 → B9 → B10 → B6.
