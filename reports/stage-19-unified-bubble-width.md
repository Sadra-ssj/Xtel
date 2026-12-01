# stage-19 — یک منبع واحد برای عرض حباب تمام‌عرض (اصلاح B5 / مورد ۹)

- **تاریخ:** 2026-12-01
- **کامیت:** کامیت همین مرحله (هش را از `git log` بگیرید)
- **مورد چک‌لیست:** ۹ (پیام‌های تمام‌عرض) — تعمیر کار stage-18
- **نوبت صف:** تعمیر B5 (صف دست نخورد: B8 بعدی است)
- **وضعیت:** پیاده شد؛ **تأییدنشدهٔ بصری** تا نصب APK بیلد تازه

## چه چیزی روی گوشی دیده شد (گزارش کاربر)

سه ایراد از اسکرین‌شات‌های نصب‌شده:

1. **متن از حباب بیرون می‌زند** و چپ‌چین/راست‌چین‌بودن خط‌ها به‌هم ریخته دیده می‌شود.
2. **حبابِ ریپلای از کادر بیرون می‌زند** (نوار پاسخ داخل پیام از لبهٔ حباب رد می‌شود).
3. **حباب عکس/ویدئو بیش از حد به‌هم می‌ریزد.**
4. در صفحهٔ تقسیم‌شده، عرض حباب با دو فرمول حساب می‌شد.

## ریشهٔ واقعی (سه باگ، نه یک ظاهر)

### ۱) عرض متن و عرض حباب از دو فرمول می‌آمدند

- `MessageObject.getMaxMessageTextWidth()` در حالت روشن `generatedWithMinSize - dp(28) - sideMenu` برمی‌گرداند.
- `ChatMessageCell.getXtelFullWidthTarget()` عرض حباب را `parentWidth - dp(10) - 48dp آواتار` حساب می‌کرد.
- برای پیام **ورودی**: متن = `parentWidth − 28` ولی حباب = `parentWidth − 58`. یعنی **۳۰dp متن پهن‌تر از حباب** بود؛
  متن راست‌به‌چپ از لبهٔ راست بیرون می‌زد (تصویر ۳) و حباب ریپلای هم با همان عددهای نامنطبق کشیده می‌شد.
- در صفحهٔ تقسیم‌شده/افقی، شاخهٔ متن سلول `Math.min(getParentWidth(), displaySize.y)` داشت؛ یعنی وقتی ارتفاع
  پنجره کوچک است، **ارتفاع به‌جای عرض** به‌عنوان عرض متن استفاده می‌شد، در حالی که `applyXtelFullWidth()`
  حباب را باز هم به عرض کامل می‌کشید.

### ۲) مدیا با هک عرض می‌شد، نه با نسبت تصویر

stage-18 پیش از محاسبهٔ استوک، `photoWidth = target; photoHeight = photoWidth * 2 + dp(20)` می‌گذاشت؛
سپس کد استوک همان دو عدد را از نسبت واقعی تصویر بازنویسی می‌کرد. نتیجه: برای عکس‌های عمودی حباب باریک
می‌شد، بعد `applyXtelFullWidth()` حباب را پهن می‌کرد و تصویرِ باریک داخل یک حباب پهن می‌ماند — همان «به‌هم‌ریختگی».

### ۳) عرضِ نهایی بعد از چیده‌شدن محتوا عوض می‌شد

`applyXtelFullWidth()` در **پایان** `setMessageContent()` فقط `backgroundWidth` را بزرگ می‌کرد؛ هر چیزی که
قبلاً با عرض قدیمی چیده شده بود (ریپلای، کپشن، نام فرستنده) با عرض تازه هم‌خوان نمی‌شد.

## کاری که انجام شد

### الف) `XtelFullWidth.java` تنها منبع هندسه شد

همهٔ عددها یک‌جا، هر چهار تابع با یک ورودی مشترک (`rowWidth` = عرض ردیف چت، `insetDp` = ستون ورودی):

| متد | کار |
|---|---|
| `insetDp(incoming, sideMenu, avatar)` | ستونی که حباب ورودی بعد از آن شروع می‌شود: منوی تاپیک (`SIDE_MENU_WIDTH` = ۷۱dp) یا آواتار (۴۸dp) |
| `bubbleWidth(row, inset)` | عرض خودِ حباب: `row − inset − ۱۲dp` (۶dp لبه از هر طرف) |
| `backgroundWidth(row, inset, media)` | همان عرض + ۳dp که سلول هنگام رسم داخل خودش می‌برد (`getBackgroundDrawableRight`) |
| `textWidth(row, inset)` | `bubbleWidth − ۲۲dp` = عرض متن داخل حباب، با پدینگ ۱۱dp از هر طرف (`textX`) |

ثابت‌ها: `EDGE_DP=6`، `DRAW_INSET_DP=3`، `TEXT_PADDING_DP=11`، `AVATAR_DP=48`. (کف `MIN_BUBBLE_DP=160`
در ادامه حذف شد — بخش «بررسی عرض با اسکریپت».)

### ب) `MessageObject.getMaxMessageTextWidth()`

با روشن‌بودن سوییچ، دیگر فرمول محلی ندارد: `inset` را با همان قاعدهٔ استوک (`needDrawAvatarInternal()` و
`sideMenuEnabled`) می‌سازد و `XtelFullWidth.textWidth(getParentWidth(), inset)` را برمی‌گرداند. یعنی متن
همیشه ۲۲dp باریک‌تر از حباب است — **بیرون‌زدن متن دیگر ممکن نیست**، حتی در صفحهٔ تقسیم‌شده.

### ج) `ChatMessageCell`

- `getXtelFullWidthInset()` عیناً همان شرطی را دارد که `getBackgroundDrawableLeft()` برای ستون آواتار دارد
  (`isAvatarVisible && (isChat || repostPreview || forceAvatar || guestchat_via_from || VERIFY)`)، پس متن و
  حباب همیشه یک ستون را کم می‌کنند.
- `getXtelFullWidthTarget()` / `getXtelFullWidthBubble()` / `getXtelFullWidthTextWidth()` فقط پاس‌دهنده به
  `XtelFullWidth` هستند؛ هیچ عدد محلی نمانده است.
- `maxWidth` متن سلول (شاخهٔ `TYPE_TEXT`/`TYPE_ARTICLE`) از `getXtelFullWidthTextWidth()` می‌آید، نه از
  `Math.min(getParentWidth(), displaySize.y)`؛ پس ارتفاع پنجره دیگر جای عرض نمی‌نشیند.
- **مدیا:** بلوک هک حذف شد. حالا بعد از محاسبهٔ نسبت استوک: عرض تصویر = `bubbleWidth − 8dp` (۸dp همان
  حاشیهٔ خود حباب مدیا) و ارتفاع = همان نسبت؛ اگر ارتفاع از سقف `min(1.25×عرض, ⅗ ارتفاع نمایشگر)` بگذرد،
  ارتفاع سقف می‌شود و عرض متناسب کم می‌شود — **هیچ تصویری کشیده نمی‌شود** و حباب دور عکسِ باریک پهن نمی‌ماند.
- `applyXtelFullWidth()` بازنویسی شد: برای متن/فایل/لینک حباب را به همان `backgroundWidth` می‌رساند، برای
  مدیا فقط از لبهٔ چت رد نمی‌شود؛ و `availableTimeWidth` هم به عرض متنِ همان حباب محدود می‌شود تا جای
  زمان/تیک با متن تصادم نکند.

### د) رفع شکست پچ روی master تازه (۱۳.۴.۰)

کلون تازهٔ `DrKLO/Telegram` (کامیت `378037a`، نسخهٔ ۱۳.۴.۰) نشان داد بند ۱۷ (`clearDraftOnServer` در
`MessagesController`) دیگر با متن جدید upstream تطبیق ندارد و پچ با `PATCH FAILED` می‌ایستاد. لنگر آن بند
به یک خط یکتا (`getMediaDataController().cleanDraft(did, 0, false);`) کوتاه شد تا با تغییرهای بعدی
upstream هم نشکند. بدون این، **بیلد بعدی روی CI هم می‌شکست**.

## بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازهٔ master (`378037a`) →
  **`ALL PATCHES APPLIED`**؛ هر ۷ `replace_exact` مرحلهٔ ۹ و همهٔ بندهای قبلی سبز.
- توازن براکت فایل‌های تغییرکرده: `ChatMessageCell` (۰,۰)، `MessageObject` (−۱,۵ مثل قبل از پچ، از
  رشته‌ها/جنریک‌ها)، `XtelFullWidth` (۰,۰).
- `applyXtelFullWidth()` یک تعریف + یک فراخوانی؛ `getXtelFullWidthTextWidth()` یک تعریف.
- **انجام‌نشده:** کامپایل جاوا (JDK در این سندباکس نیست و نصبش نیاز به root دارد) و ساخت APK (NDK/امضا
  فقط روی CI). پس این تغییر با «اعمال پچ + بررسی ساختاری» تأیید شده، نه با کامپایل.
- بیلد stage-18 (`46529500851`): هر دو job بیلد **success** شدند و APK امضاشده ساخته شد، ولی job
  `Publish to Releases` در گام `Create GitHub Release` **failure** خورد؛ پس ریلیز تازه‌ای منتشر نشد
  (آخرین ریلیز همان `xtel-21`). این مرحله یک بیلد تازه می‌گیرد تا هم اصلاح‌ها منتشر شوند و هم اگر
  خطای انتشار تکرار شد، دوباره دیده شود.

## نتیجهٔ بیلد stage-19 (ران `46559949545` روی `180256e`) — شکست، و علتش کد ما نبود

| بررسی | نتیجه |
|---|---|
| گام `Apply Xtel patches` | **success** — هر ۵۰ ورودی روی master تازه نشست |
| گام `Make sure the app is com.xtel.app` | success |
| گام `Build release APK` (هر دو ABI) | **failure** پس از ۱m۱۲s |
| گام `Create GitHub Release` | failure (چون APK نبود) |
| ریلیز تازه | ساخته نشد؛ `releases/latest` هنوز **`xtel-21`** است |

خطا از لاگ gradle (`ci/gradle-arm64-v8a.tail.log`):

```
* What went wrong:
A problem occurred evaluating project ':TMessagesProj'.
> Failed to apply plugin 'com.android.internal.library'.
   > The option 'android.defaults.buildfeatures.buildconfig' is deprecated.
     The current default is 'false'.
     It was removed in version 9.0 of the Android Gradle plugin.
BUILD FAILED in 1m 12s
```

**ریشه:** یک ساعت پیش از شروع ران، upstream `DrKLO/Telegram` کامیت `378037ad` («update to 13.4.0 (7371)»،
2026-12-01 05:17 +0400) را push کرد که Android Gradle plugin را از **8.13.2** به **9.5.2** و Gradle را از
**8.13** به **9.9.2** برد، ولی خط `android.defaults.buildfeatures.buildconfig=true` را در
`gradle.properties` جا گذاشت. AGP 9 این گزینه را حذف کرده و **پروژه را اصلاً configure نمی‌کند** — یعنی خطا
پیش از کامپایل هر خط جاوا رخ می‌دهد. ران stage-18 سه ساعت قبل‌تر روی `5fc363df` (13.3.1، AGP 8.13.2) ساخته
شده بود؛ پس این یک **رگرسیون upstream** است، نه اثر پچ‌های Xtel (گام اعمال پچ سبز بود).

**اصلاح (در همین مرحله):** یک گام تازه در ورک‌فلو پیش از بیلد، همان خط را با `sed` از `src/gradle.properties`
حذف می‌کند. `TMessagesProj/build.gradle` خودش `buildFeatures { buildConfig true }` دارد، پس حذف این خط
عمومی هیچ چیزی را خاموش نمی‌کند. `sed` idempotent است: اگر upstream خودش خط را بردارد، گام بی‌اثر و بی‌خطا
می‌مانَد. در `reports/DEFECTS.md` به‌عنوان **D10** ثبت شد.

## بررسی عرض با اسکریپت (`tools/check_full_width.py`)

عددها از خود `patch_files/files/XtelFullWidth.java` خوانده می‌شوند (نه کپی دستی)، بعد چهار تابع عیناً
بازپخش و `dp()` مثل `AndroidUtilities.dp()` کوتاه می‌شود. برای هر حالت چک می‌شود: حباب بعد از ستون ورودی
داخل ردیف بماند، متن + ۲×۱۱dp داخل حباب بماند، و عرض مدیا (حباب − ۸dp) مثبت بماند.

**اجرای اول — ۵ مورد از ۲۵ مورد رد شد:**

```
360dp split @3 incoming, avatar      row 540  bubble 480  text 414  FAIL: bubble past the row by 84px; text past the row by 120px
360dp split @3 outgoing, topics      row 540  bubble 480  text 414  FAIL: bubble past the row by 153px; text past the row by 189px
412dp split @2.62 incoming, avatar   row 540  bubble 420  text 363  FAIL: bubble past the row by 6px; text past the row by 35px
412dp split @2.62 outgoing, topics   row 540  bubble 420  text 363  FAIL: bubble past the row by 66px; text past the row by 95px
480dp split @3 outgoing, topics      row 720  bubble 480  text 414  FAIL: text past the row by 9px
```

**علت:** کف `MIN_BUBBLE_DP=160` با `Math.max` **بر** عرض واقعی ردیف پیروز می‌شد. در صفحهٔ تقسیم‌شده،
ردیف ۱۸۰dp است؛ با ستون آواتار (۴۸dp) یا ستون تاپیک (۷۱dp) فضای واقعی ۱۲۰dp یا ۹۷dp می‌شود، ولی حباب
۱۶۰dp می‌مانْد و از لبهٔ چت بیرون می‌زد — همان بیرون‌زدگی‌ای که کاربر در صفحهٔ تقسیم‌شده گزارش کرده بود.

**اصلاح:** کف از `bubbleWidth()` و کف ۶۰dp از `textWidth()` برداشته شد (کمینه `1dp` شد). در عرض‌های واقعی
گوشی این کف هیچ‌وقت فعال نمی‌شد، پس ظاهر عادی تغییر نمی‌کند؛ فقط پنجرهٔ باریک دیگر نمی‌تواند حبابی پهن‌تر
از ردیف خودش بسازد. قاعده در کد نوشته شد: **ردیف همیشه سقف است.**

**اجرای دوم — ۲۵ از ۲۵ مورد سبز (`exit=0`):**

| عرض صفحه | density | ردیف (px) | حباب ورودی+آواتار | متن | حباب منوی تاپیک | متن |
|---|---|---|---|---|---|---|
| ۳۶۰dp | ۳ | ۱۰۸۰ | ۹۰۰ | ۸۳۴ | ۸۳۱ | ۷۶۵ |
| ۴۱۲dp | ۲.۶۲۵ | ۱۰۸۱ | ۹۲۴ | ۸۶۷ | ۸۶۴ | ۸۰۷ |
| ۴۸۰dp | ۳ | ۱۴۴۰ | ۱۲۶۰ | ۱۱۹۴ | ۱۱۹۱ | ۱۱۲۵ |
| ۳۶۰dp تقسیم‌شده | ۳ | ۵۴۰ | ۳۶۰ | ۲۹۴ | ۲۹۱ | ۲۲۵ |
| ۴۱۲dp تقسیم‌شده | ۲.۶۲۵ | ۵۴۰ | ۳۸۳ | ۳۲۶ | ۳۲۳ | ۲۶۶ |
| ۴۸۰dp تقسیم‌شده | ۳ | ۷۲۰ | ۵۴۰ | ۴۷۴ | ۴۷۱ | ۴۰۵ |
| پنجرهٔ ۲۲۰dp | ۲ | ۴۴۰ | ۳۲۰ | ۲۷۶ | — | — |

در همهٔ حالت‌ها متن **دقیقاً ۲۲dp** باریک‌تر از حباب است و حباب ۱۲dp از ردیف کم می‌کند (۶dp از هر طرف)،
پس `text + 11dp` هرگز از حباب بیرون نمی‌زند. این یک بررسی ریاضی/ساختاری است، نه مشاهدات روی دستگاه.

## نتیجهٔ ران stage 19b — سبز شد

| بررسی | نتیجه |
|---|---|
| ران | [`46584445619`](https://github.com/Sadra-ssj/Xtel/actions/runs/46584445619) روی `eee4f34` |
| هر سه job | **success** (`Release arm64-v8a`، `Release armeabi-v7a`، `Publish to Releases`) |
| گام ۸ (`Drop the gradle option …`) | success — AGP 9 دیگر پروژه را نمی‌کشد |
| گام‌های ۱۵/۱۶/۱۷ هر ABI | بیلد، جمع‌آوری و امضا success |
| ریلیز | **`xtel-23`** با `Xtel-arm64-v8a.apk` (۴۴٬۹۷۲٬۱۹۲ بایت) و `Xtel-armeabi-v7a.apk` (۴۴٬۳۷۰٬۰۸۸ بایت) |

یعنی اصلاح D10 جواب داد و APK تازه برای تأیید بصری B5 آماده است:
[arm64-v8a](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-23/Xtel-arm64-v8a.apk) ·
[armeabi-v7a](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-23/Xtel-armeabi-v7a.apk).

## مانده

- **تأیید بصری این APK** (هم‌عرض‌بودن متن/عکس/فایل، نبود بیرون‌زدگی ریپلای، درست‌بودن چپ‌چین/راست‌چین
  فارسی، و برگشت فوری با خاموش‌کردن سوییچ) — تا گزارش کاربر «تأییدنشده» می‌ماند.
- **تأیید بصری روی APK:** هم‌عرض‌بودن متن/عکس/فایل، نبود بیرون‌زدگی در ریپلای، درست‌بودن چپ‌چین/راست‌چین
  متن فارسی، و برگشت فوری با خاموش‌کردن سوییچ. اگر جایی هنوز به‌هم ریخت، عددهای `XtelFullWidth`
  (`EDGE_DP`/`TEXT_PADDING_DP`/`AVATAR_DP`) تنها نقطهٔ اصلاح‌اند — نه جای دیگر.
- آلبوم چندعکسی، ویدئوی گرد، استیکر و پیام سیستمی/تاریخ همچنان مستثنا هستند (دلیل در stage-18).
