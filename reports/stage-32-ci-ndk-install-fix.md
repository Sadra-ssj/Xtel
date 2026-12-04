# stage-32 — رفع شکست بیلد `47227691142`: نصب NDK دوم پیش از بیلد

تاریخ: ۲۰۲۶-۱۲-۰۴ · کامیت: کامیت جاری · شاخه: `main`

## شکست

ران `47227691142` روی کامیت `7620773` (stage-31) **failure** شد؛ هر دو job فقط ۲۰ ثانیه
عمر کردند و `Publish to Releases` هم به همین دلیل APK نداشت:

```
144686238492 Release arm64-v8a      failure  (step 15: Build release APK)
144686238914 Release armeabi-v7a     failure  (step 15: Build release APK)
144711321783 Publish to Releases    failure  (step 4: Create GitHub Release - no APKs)
```

لاگ `ci/gradle-arm64-v8a.tail.log`:

```
> Configure project :media:lib-effect-ndk
Preparing "Install NDK (Side by side) 28.2.13676358 v.28.2.13676358".
Warning: An error occurred while preparing SDK package NDK (Side by side) 28.2.13676358:
  Error reading Zip content from a SeekableByteChannel.:
Caused by: com.android.builder.sdk.InstallFailedException:
  Failed to install the following SDK components:
    ndk;28.2.13676358 NDK (Side by side) 28.2.13676358
BUILD FAILED in 20s
```

**علت ریشه‌ای از پچ‌های Xtel نیست.** هیچ خطی از سورس‌های ما کامپایل نشد؛ خطا در مرحلهٔ
configure رخ داد. تلگرام ۱۳.۴.۳ ماژول تازهٔ `media:lib-effect-ndk` را اضافه کرده که با NDK
**۲۸.۲.۱۳۶۷۶۳۵۸** بیلد می‌شود، ولی ورک‌فلو فقط `ndk;27.2.12479018` را نصب می‌کرد و در گام
«Free disk space» همهٔ NDKهای دیگر (از جمله ۲۸) را پاک می‌کرد. در نتیجه Android Gradle Plugin
در حین configure خودش شروع به دانلود NDK ۲۸ کرد و دانلود ناقص/خراب برگشت
(`Error reading Zip content from a SeekableByteChannel` — همان علامت زیپ نیمه‌دانلود‌شده).

## تغییر

فقط `.github/workflows/xtel-release.yml` (بدون تغییر در `patch_files/`؛ زیپ دست‌نخورده و همگام):

1. `NDK_EXTRA_VERSION: 28.2.13676358` به env اضافه شد.
2. گام «Free disk space»: NDKهای دیگر پاک می‌شوند ولی **هر دو** نسخهٔ لازم می‌مانند.
3. گام «Install Android SDK parts» بازنویسی شد:
   - تابع `install_part` با **۳ تلاش**؛ قبل از تلاش بعدی، پوشهٔ نیمه‌نصب همان بسته و
     `$HOME/.android/cache` پاک می‌شود و ۱۰ ثانیه صبر می‌کند.
   - `ndk;28.2.13676358` هم صریح نصب می‌شود (نه با AGP در حین configure بیلد).
   - در پایان وجود `source.properties` هر دو NDK بررسی می‌شود و `df -h /` چاپ می‌شود.
4. مارکر خط ۲ ورک‌فلو bump شد (`stage 32`) تا بیلد تازه اجرا شود.

## بررسی

- `yaml.safe_load` روی ورک‌فلوی تازه: **ok** (jobها: `build`، `publish`).
- `bash -n` روی متن شل گام‌های «Free disk space» و «Install Android SDK parts»: **rc 0**.
- `python3 patch_files/make_zip.py --check` → `up to date: Xtel-patch.zip matches patch_files/ (55 entries)`.
- NDK ۲۸ در فایل `source.properties` بررسی می‌شود؛ اگر نصبش پس از ۳ تلاش شکست بخورد،
  job همان‌جا با پیام روشن می‌ایستد و دانلود خراب دوره نمی‌شود.
- کامپایل اندروید در این محیط ممکن نیست؛ نتیجهٔ واقعی فقط از ران بعدی روی Actions می‌آید.

## ران تازه

- کامیت `a5a02e9` روی `main` پوش شد و ران `47237371210` همان لحظه شروع شد
  (`Release arm64-v8a` و `Release armeabi-v7a`، ساعت ۰۰:۳۵:۳۸ UTC).
- در همان دقایق اول (جایی که ران قبلی در configure می‌مرد) شکستی رخ نداد؛ اما
  گزارش گام‌های job فقط پس از پایان job از API خواندنی است، پس سبز‌شدن گام نصب NDK
  در همین ران هنوز مستقیماً دیده نشده — تنها نتیجهٔ قطعی، پایان خود ران است.

## مانده

- تا سبز‌شدن ران تازه: ریلیز `xtel-NN` با ۴ asset (`Xtel-arm64-v8a.apk`،
  `Xtel-armeabi-v7a.apk`، `Xtel-patch.zip`، `xtel-release.yml`).
- بخش ۲ صفحهٔ اصلی چت‌ها (موارد ۴ و ۱۷) هنوز صف اول `reports/BACKLOG.md` است.
