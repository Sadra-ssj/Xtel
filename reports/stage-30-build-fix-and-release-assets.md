# stage-30 — رفع شکست بیلد `47148495069` + گذاشتن زیپ و ورک‌فلو در ریلیز

- تاریخ: 2026-12-03
- کامیت: کامیت جاری (پوش روی `main`)
- ورودی: (۱) نتیجهٔ بیلد stage-29 که **قرمز** شد، (۲) درخواست کاربر: «زیپ و فایل ورک‌فلو را در یک ریلیز نسخه‌دار GitHub بگذار تا لینک دانلود مستقیم و دائمی release داشته باشم، به‌همراه APK همان بیلد.»

## ۱. هدف

1. پیدا کردن و رفع علت واقعی شکست بیلد `47148495069` (روی `d143288`) تا APK ساخته شود.
2. طوری‌که از این پس هر ریلیز نسخه‌دار (`xtel-NN`) **همراه با APK**، خودِ `Xtel-patch.zip` و `xtel-release.yml` را هم به‌عنوان asset داشته باشد؛ لینک `releases/download/...` دائمی است و به کامیت وابسته نیست.

## ۲. تحلیل شکست

- ران `47148495069`: هر سه job قرمز. در هر دو job ماتریس، گام ۱۵ «Build release APK» شکست خورد و گام ۱۶ (جمع‌آوری APK) skip شد؛ job `Publish to Releases` با پیام «No APKs were produced» شکست خورد. پس **هیچ APK‌ای تولید نشد** و آخرین ریلیز هنوز `xtel-37` است (از کامیت قبلی، نه از پچ stage-29).
- لاگ Gradle در `ci/gradle-arm64-v8a.tail.log` (شاخهٔ `main`، پوش‌شده توسط خود CI):

  ```
  DialogsActivity.java:3102: error: cannot find symbol
      .setInterpolator(CubicBezierInterpolator.EASE_OUT_QUAD)
                                              ^
    symbol:   variable EASE_OUT_QUAD
    location: class CubicBezierInterpolator
  > Task :TMessagesProj:compileReleaseJavaWithJavac FAILED
  BUILD FAILED in 1h 27m 57s
  ```

- ریشه: ثابتِ `EASE_OUT_QUAD` در `CubicBezierInterpolator` تلگرام **وجود ندارد**. ثابت‌های واقعی ۱۳.۴.۳:
  `DEFAULT`، `EASE_OUT`، `EASE_OUT_QUINT`، `EASE_IN`، `EASE_BOTH`، `EASE_OUT_BACK`، `Emphasized`،
  `EmphasizedDecelerate`، `EmphasizedAccelerate`، `StandardDecelerate`.
- این کد در **stage-28 (بند ۳۲، مورد ۱۱)** اضافه شده بود؛ `javalang` فقط سینتکس را می‌سنجد و
  نمی‌تواند نبودِ یک ثابت را ببیند، پس تا اولین کامپایل واقعی پنهان ماند. ثبت در `DEFECTS.md` به‌عنوان **D12**.
- تنها یک خطا گزارش شد؛ یعنی بقیهٔ کدهای stage-29 (`ChatActivity`) با نمادهای موجود حل شده‌اند
  (`R.string.EventLog`، `R.string.GroupAddMembers`، `msg_log`/`msg_contact_add`،
  `GroupCreateActivity`، `MessagesController.addUsersToChat`) و باید فقط همین یک خطا رفع می‌شد.

## ۳. پچ

1. `patch_files/apply_patches.py` — بند ۳۲: `CubicBezierInterpolator.EASE_OUT_QUAD` →
   `CubicBezierInterpolator.EASE_OUT_QUINT` (همان چیزی که خود `DialogsActivity` در انیمیشن‌هایش
   استفاده می‌کند؛ افکت همان نرمی ۱۸۰ms را دارد و چیزی از ظاهر عوض نمی‌شود).
2. `.github/workflows/xtel-release.yml`:
   - job `publish` یک گام `actions/checkout@v4` گرفت تا فایل‌های مخزن در همان job موجود باشند.
   - `gh release create` حالا `apks/*.apk Xtel-patch.zip .github/workflows/xtel-release.yml` را آپلود
     می‌کند؛ یعنی هر ریلیز = دو APK + زیپ پچ + ورک‌فلوی همان بیلد.
   - متن notes ریلیز هم assetهای تازه را توضیح می‌دهد.
   - مارکر خط ۲ به `stage 30` بامپ شد.

## ۴. بررسی انجام‌شده

- کلون تازهٔ `DrKLO/Telegram` (`ac44f6f`، ۱۳.۴.۳) → `python3 patch_files/apply_patches.py /tmp/tg patch_files/files`
  → **`ALL PATCHES APPLIED`** (۳۳ بند).
- `javalang` روی `DialogsActivity.java` (۱۴٬۸۷۵ خط) و `ChatActivity.java` (۴۹٬۲۴۵ خط) → **ok**.
- نمادها در سورس واقعی: `EASE_OUT_QUINT` در `CubicBezierInterpolator` هست و `DialogsActivity`
  ایمپورتش را دارد؛ `msg_log`/`msg_contact_add` در چهار چگالی (`webp`)،
  `strings.xml` سطر ۹۸۷ `EventLog` و سطر ۵۴۶ `GroupAddMembers`؛
  `MessagesController.addUsersToChat(TLRPC.Chat, BaseFragment, ArrayList<TLRPC.User>, int, Consumer, Consumer, Runnable)` سطر ۱۳۶۶۸.
- `grep EASE_OUT_QUAD` در پچ و فایل‌های جاوا: **صفر** مورد باقی مانده.
- زیپ: `python3 patch_files/make_zip.py` → ۵۳ ورودی، `--check` = **up to date**.
- **کامپایل اندروید در این محیط ممکن نیست** (SDK/NDK نیست)؛ اعتبار نهایی با بیلد CI سنجیده می‌شود.

## ۵. باقی‌مانده

- نتیجهٔ ران بیلد تازه و شمارهٔ ریلیز (`xtel-38` یا بالاتر) + لینک assetها باید در `PROGRESS.md` ثبت شود.
- مورد ۱۹ (بخش ۲): سه اکشن ساختنی — Go to first message، Add to Folder، Add to Favorites — دست‌نخورده مانده.
- تأیید بصری روی APK برای سطرهای ۱، ۲، ۳، ۴، ۷، ۱۱، ۱۳، ۱۶، ۱۷، ۱۸، ۱۹ باز است.
