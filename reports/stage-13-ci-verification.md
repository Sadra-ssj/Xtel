# stage-13 — دنبال‌کردن بیلد CI و تلاش برای تأیید کامپایل

- تاریخ: 2026-11-30
- کامیت کد: `74009f5` (تغییرات stage-12) — کامیت ابزار تأیید: `6cbecae`
- هدف: رساندن بیلد `Sadra-ssj/Xtel` برای هدِ `main` به نتیجهٔ سبز و تأیید آرتیفکت APK
- نتیجه: **تأیید نشد — Actions در این بازه هیچ ران یا گزارشی تولید نکرد** (جزئیات پایین)

## چرا نمی‌شود ران را از این محیط خواند

- مخزن خصوصی است: `https://api.github.com/repos/Sadra-ssj/Xtel` → `404` بدون توکن،
  `git ls-remote https://github.com/Sadra-ssj/Xtel.git` → درخواست یوزرنیم.
  یعنی نه API، نه لاگ، نه آرتیفکت از داخل این سندباکس قابل خواندن نیست؛ فقط `cloud_git`
  (fetch/pull/push) با اعتبار سمت سرور کار می‌کند و آن هم به Actions دسترسی ندارد.
- پس یک کانال گزارش داخل خودِ ورک‌فلو ساخته شد تا نتیجه از راه `git` خواندنی شود:
  - بیلد با `set -o pipefail` اجرا می‌شود و خروجی gradle در `gradle-<abi>.log` ذخیره می‌شود،
    پس exit code گریدل حفظ می‌شود.
  - یک step با `if: always()` و `continue-on-error: true` فایل `status.txt` (شامل run_id،
    commit، ABI، وضعیت جاب، فهرست و حجم APKهای امضاشده) و ۶۰۰۰ خط آخر لاگ گریدل را در
    شاخهٔ `ci-log-<abi>` می‌گذارد؛ step مشابهی در جاب `publish` شاخهٔ `ci-log-publish` را می‌سازد.
    `continue-on-error` برای این است که خطای خودِ گزارش‌دهی هرگز بیلد را قرمز نکند.

## شواهد «ران نشدن» در این بازه

| زمان (UTC) | رویداد |
|---|---|
| 2026-11-29 23:51 | push کامیت `6cbecae` (marker `stage 6`) روی `main` |
| 23:52 → 03:08 | هر ۵ تا ۱۰ دقیقه: `cloud_git fetch branch=ci-log-arm64-v8a` → `couldn't find remote ref` |
| 02:45 | پروب: workflow سادهٔ `ci-probe.yml` روی شاخهٔ `ci-log-probe` push شد (job یک‌دقیقه‌ای که فقط یک شاخهٔ نشانه می‌سازد) |
| 03:08 | `cloud_git fetch branch=ci-probe-ok` → `couldn't find remote ref`؛ یعنی حتی جاب تریویال هم اجرا نشد |

نتیجه: در این بازه GitHub Actions برای این مخزن اجرایی نداشته است (ران نشده، یا در صف بی‌پایان
مانده، یا به‌خاطر وضعیت Billing/Enabled شروع نشده). این همان محدودیتی است که قبلاً در
`reports/build-error-triage.md` برای جاب `Publish to Releases` ثبت شده بود.

## کاری که برای سبز بودن کامپایل انجام شد (بدون اجرای CI)

همهٔ نقاط پرخطر تغییرات stage-12 یک‌بار دیگر با سورس واقعی مخزن تطبیق داده شد:

| نقطه | بررسی |
|---|---|
| `getSearchFieldHeightDp()` | یک‌بار تعریف شده؛ `animatorSearchVisible` فیلد `DialogsActivity` است و از کلاس داخلی `ViewPage` (`getActionBarFullHeight`) قابل دسترسی است |
| `getMaxScrollYOffset()` / `translateListHeight` / `scrollAdditionalOffset` / `canScrollDy` | همه عدد/`float` برمی‌گردانند، امضاها هم‌خوان است؛ `Math.max(0, float)` و `dp(...)` نوع‌ها درست‌اند |
| `createView(final Context context)` | متغیر `context` در نقطهٔ افزودن دکمهٔ چپ در scope است |
| دکمهٔ چپ `ActionBar` | `ActionBar extends FrameLayout` است و `addView(view, FrameLayout.LayoutParams)` می‌گیرد؛ `LayoutHelper.createFrame(...)` و `Theme.createSelectorDrawable(int,int)` موجودند |
| `Theme.xtelPinkifyBlueAccents` | `getTempHsv(int)` عمومی، `Color` و `SparseIntArray` ایمپورت‌شده، فراخوانی داخل `refreshThemeColors` روی `SparseIntArray colors` |
| `XtelStatusDrawable` | همهٔ APIها (`drawArc` با ۸ آرگومان، `drawRoundRect(RectF,...)`, `LinearGradient`) در Android موجودند؛ ارجاع از `ActionBar.setTitleOverlayText` با FQN |
| هدر پروفایل `XtelSideMenu` | `AvatarDrawable.setInfo(int, TLRPC.User)`، `BackupImageView.setRoundRadius/setForUserOrChat`، `UserConfig.getCurrentUser(): TLRPC.User`، `PhoneFormat.getInstance().format(String)`، `UserObject.getUserName(TLRPC.User)` — همه با سورس چک شدند |
| اعمال پچ | روی کلون تازهٔ `DrKLO/Telegram` (`5fc363d`): `ALL PATCHES APPLIED`، هر ۲۹ بند |
| سینتکس جاوا | توازن آکولاد/پرانتز/براکت ۷ فایل دست‌خورده سالم |
| YAML ورک‌فلو | با `pyyaml` پارس شد؛ ۲ جاب و ترتیب stepها درست است |
| زیپ پچ | ۴۸ ورودی، سطح ۹، هش هر ورودی با دیسک یکی |

## تأییدنشده (صریح)

- **کامپایل واقعی اندروید اجرا نشد** (نه CI، نه SDK محلی) — پس «سبز بودن» تأیید نشده.
- **هیچ APK ساخته/تأیید نشد**؛ نام و حجم آرتیفکت در دست نیست.
- ظاهر: نقطه‌های رنگی نوار بالا، سپر پروکسی، صورتی‌شدن تم روز/شب، جای دکمهٔ منو، هدر پروفایل —
  فقط با نصب APK قابل تأیید است و تأیید نشده.

## کاری که وقتی Actions دوباره اجرا شود خودکار انجام می‌شود

ورک‌فلوی فعلی `main` (کامیت `6cbecae`) با هر push روی `main` که فایل ورک‌فلو را تغییر دهد اجرا
می‌شود و در پایان جاب، `ci-log-arm64-v8a` / `ci-log-armeabi-v7a` / `ci-log-publish` را می‌سازد.
با `cloud_git fetch` روی همان شاخه‌ها، `status.txt` و `gradle.tail.log` خواندنی می‌شوند.

## یادداشت‌های پاک‌سازی

- شاخه‌های `ci-log-probe` (شامل `ci-probe.yml`) و `ci-channel-probe.txt` فقط برای آزمایش کانال
  ساخته شدند و روی `main` نیستند؛ شاخه‌های `ci-log-*` هم فقط گزارش بیلد هستند.
- `main` دست‌نخورده از نظر کد است: تنها کامیت تازهٔ آن `6cbecae` است (ورک‌فلو)، و کد اپ همان `74009f5`.
