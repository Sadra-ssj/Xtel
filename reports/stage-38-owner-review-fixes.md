# stage-38 — رفع هشت ایراد بازبینی مالک روی `xtel-55`

تاریخ: ۲۰۲۶-۱۲-۰۵ · کامیت: کامیت همین مرحله · ورودی: تصاویر و متن بازبینی مالک روی بیلد `xtel-55`

## منبع

مالک هشت ایراد را روی APK `xtel-55` با تصویر گزارش کرد (صفحهٔ اصلی چت‌ها). ترتیب زیر همان ترتیب
گزارش است. همه در بند `35` فایل `patch_files/apply_patches.py` و فایل‌های کمکی `patch_files/files/`
پیاده شدند؛ هیچ فایلی از کلون تلگرام دستی ویرایش نشد.

## ۱) سه‌نقطهٔ بالا سمت راست کل برنامه را می‌بست

**ریشه (واقعی، از سورس ۱۳.۴.۳):** `ItemOptions.getLinearLayout()` فقط در سازندهٔ swipeback مقدار
می‌گیرد و در منوی معمولی `null` است. ردیف‌های سوییچ Proxy / Ghost Mode که stage-31 با
`io.getLinearLayout().addView(...)` ساخته می‌شدند، هنگام باز شدن منو `NullPointerException` می‌دادند
و اپ بسته می‌شد. **رفع:** `io.addView(row)` که خودش `linearLayout` یا `lastLayout` را انتخاب می‌کند
(`ActionBarPopupWindowLayout` هم `addView(View, LinearLayout.LayoutParams)` را به LinearLayout
داخلی forward می‌کند). هیچ ردیفی از منو حذف نشد.

## ۲) «Xtel» چسبیده به لبه و روی سه‌خط + هم‌خط نبودن سه‌خط با ذره‌بین و سه‌نقطه

**ریشه:** `ActionBar` فرزندان خودش را با `childTop = (bottom - top - height) / 2` می‌چیند و
`bottom - top` شامل ارتفاع نوار وضعیت است؛ منو و عنوان با `additionalTop` پایین‌تر می‌آیند. پس
دکمهٔ ۴۸dp با `CENTER_VERTICAL` دقیقاً نصف ارتفاع نوار وضعیت (۱۲dp) بالاتر می‌افتاد. عنوان هم از
۱۸dp شروع می‌شد و روی همان دکمه می‌نشست.

**رفع:**
- دکمهٔ سه‌خط: `Gravity.LEFT | Gravity.BOTTOM` با `bottomMargin=4dp` → مرکز در `inset+28dp`، همان
  خط آیکون‌های منو (فرمول مستقل از ارتفاع نوار وضعیت).
- عنوان: `actionBar.setAdditionalTextLeft(dp(TOP_BAR_NAME_LEFT_DP - TOP_BAR_TEXT_LEFT_DP))` یعنی شروع
  از ۶۴dp (۴۸dp دکمه + ۱۶dp فاصله)؛ `TOP_BAR_NAME_LEFT_DP = 48 + 16` در `XtelChatsScreen`.
- `actionBar.setTitleRightMargin(dp(48))` تا نام فولدر باز در عنوان قبل از آیکون‌ها ellipsize شود و
  روی ذره‌بین/گلیف روح نریزد.

## ۳) خط بین چت‌ها حذف شده بود + بازطراحی مینیمال ردیف‌ها

تلگرام خودش در `DialogsAdapter` گذاشته `cell.useSeparator = false; // nextDialog != null`؛ برای
همین خطی نبود. **رفع:** `useSeparator = nextDialog != null` و `fullSeparator` زیر بلوک پین‌شده‌ها، و
خط از `messagePaddingStart + 4` (زیر عنوان) شروع می‌شود.

بازطراحی ردیف در سبک لیست Xtel:
- عنوان وسط ارتفاع ردیف (از stage-36) و **ساعت روی همان خط عنوان** (`timeTop` مرکز عمودی)، تیک‌ها
  هم‌خط ساعت (`checkDrawTop = timeTop`).
- بج نخوانده زیر ساعت، ۶dp بالای لبهٔ پایین (`countTop = height - 21 - 6`)، پس با ساعت و چشم
  تداخل ندارد.
- پین کنار ساعت در سبک لیست رسم نمی‌شود (پس‌زمینهٔ پین‌شده می‌ماند) چون ساعت ۲۰dp جابه‌جا می‌شد و
  زیر چشم می‌رفت.
- **نماد ویدئو/عکس جلوی آواتار حذف شد** (بند ۴): آن سه‌تایی `thumbImage` که تلگرام کنار آواتار
  برای «پیام آخر مدیا است» می‌کشد، با نبودن خط پیام آخر بی‌معنی بود.
- **پیل صورتی «Open» حذف شد** (بند ۴): `allowBotOpenButton` + `bot_has_main_app` در مختصات پایین-راست
  ردیف کشیده می‌شد، همان‌جا که چشم است.

## ۴) نماد چشم، پنجرهٔ پیش‌نمایش و کلمهٔ Open

- `XtelPreviewGlyph` بازنویسی شد: خط نازک ۱.۴dp با مردمک کوچک در `Theme.key_dialogTextGray3`، و در
  حالت فشرده `#e91e78`؛ `setActive(boolean)` تازه است. ناحیهٔ لمس ۳۰dp (`LIST_EYE_TOUCH_DP`) و
  خودِ گلیف ۲۰dp، فاصله از لبه ۱۲dp.
- پنجرهٔ `XtelGhostPreview` بازطراحی شد: هر پیام یک بلوک است (فرستنده بولد + متن، حداکثر ۴ خط،
  ساعت ۱۱sp در انتهای همان بلوک) به‌جای دو TextView پشت‌سرهم؛ سرصفحه ۱۲sp، پدینگ ۲۰dp.
- «Open» که روی چشم افتاده بود، همان پیل `BotOpen` تلگرام بود که در بند ۳ حذف شد؛ دکمهٔ
  «Open chat» پنجرهٔ پیش‌نمایش سرجایش است.

## ۵) گیف روح روی ذره‌بین + دیده‌نشدن واضح آن

دو ریشه داشت:
1. جای دکمه ۴۸dp از راست بود؛ دقیقاً روی ناحیهٔ لمس ذره‌بین (`W-96..W-48`). → `96dp` از راست
   (`TOP_BAR_GHOST_RIGHT_DP`) و ۴۰dp ناحیهٔ لمس، `Gravity.RIGHT | Gravity.BOTTOM` با
   `bottomMargin=8dp` تا هم‌خط آیکون‌ها باشد.
2. `XtelGhostGlyph` هیچ `getIntrinsicWidth/Height` نداشت، پس ImageView با `CENTER` آن را با اندازهٔ
   نامعلوم (−1) می‌کشید و گلیف عملاً دیده نمی‌شد. → intrinsic = ۲۰dp و طرح تازه: دیسک صورتی با
   هالهٔ نرم و روح سفید داخلش (روی نوار سفید و تیره خوانا).

## ۶) نوار فولدرها: بزرگ، پراکنده و بیرون از کادر

در حالت فقط-آیکون، عرض تب `44dp` بود و **عرض پیل شمارنده هم اضافه می‌شد** (≈۳۰dp)؛ با ده فولدر
نوار اسکرول می‌خورد. **رفع:**
- `FOLDER_ICON_ONLY_DP = 36`، `FOLDER_STRIP_DP = 40`، `FOLDER_ICON_DP = 18`،
  `FOLDER_PADDING_DP = 8`، `FOLDER_ICON_GAP_DP = 4`.
- شمارنده در حالت فقط-آیکون به یک **نقطهٔ ۲.۶dp** روی گوشهٔ گلیف تبدیل شد و از محاسبهٔ عرض حذف شد؛
  یازده فولدر در یک ردیف جا می‌شوند.
- در حالت ویرایش فولدرها همان بلوک پیل/حذف قبلی رسم می‌شود (حذف فولدر از دست نرود).

## ۷) کادر سرچ روی سه‌خط

stage-28 فقط `onSearchFieldVisibilityChanged` را می‌گرفت و در مسیرهای دیگر (سوایپ/بازگشت) دکمه
می‌ماند. **رفع:** `xtelSetMenuButtonHidden(show)` از داخل `showSearch(...)` صدا زده می‌شود (همان
تابعی که `animatorSearchVisible` را ست می‌کند)، دکمه در ۱۵۰ms محو/کوچک می‌شود، `GONE` می‌شود و
لمس نمی‌گیرد، و با بستن جست‌وجو برمی‌گردد. `onlySelect` دست‌نخورده است.

## ۸) فایل‌های تغییریافته

| فایل | تغییر |
|------|--------|
| `patch_files/apply_patches.py` | بند `35` (stage 38): هر هشت مورد بالا |
| `patch_files/files/XtelChatsScreen.java` | عددهای نوار بالا/فولدر + `LIST_EYE_TOUCH_DP` + مستند کلاس |
| `patch_files/files/XtelPreviewGlyph.java` | چشم نازک و مینیمال + `setActive` |
| `patch_files/files/XtelGhostGlyph.java` | دیسک صورتی + روح سفید + intrinsic ۲۰dp |
| `patch_files/files/XtelGhostPreview.java` | ردیف‌های یک‌بلوکی + سرصفحهٔ کم‌رنگ |
| `.github/workflows/xtel-release.yml` | مارکر خط ۲ → `stage 38` |
| `Xtel-patch.zip` | بازسازی، ۶۰ ورودی، `up to date` |

## بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tgY patch_files/files` روی کلون تازهٔ
  `DrKLO/Telegram@ac44f6f261e74c46f0775e87860fd06669e61b09` (همان کامیت قفل‌شدهٔ ورک‌فلو):
  **`ALL PATCHES APPLIED`**.
- `javalang` روی هشت فایل تغییریافته: **parse OK** (`DialogsActivity`، `DialogCell`،
  `DialogsAdapter`، `FilterTabsView`، `XtelPreviewGlyph`، `XtelGhostGlyph`، `XtelGhostPreview`،
  `XtelChatsScreen`).
- نمادها در سورس واقعی چک شدند: `ActionBar.setAdditionalTextLeft`/`setTitleRightMargin`،
  `ActionBarPopupWindowLayout.addView(View, LinearLayout.LayoutParams)`، `countTop`/`timeTop`/
  `checkDrawTop` فیلدهای `DialogCell`، `LocaleController.stringForMessageListDate`،
  `LayoutHelper.createLinear(int,int,float)`، `ItemOptions.addView(View)`.
- `python3 patch_files/make_zip.py` → ۶۰ ورودی؛ `--check` → `up to date`.

## نتیجهٔ ران

- ران `47458121089` روی کامیت `d10149c` (همان کامیت این مرحله): **success** — هر سه job
  (`Release arm64-v8a`، `Release armeabi-v7a`، `Publish to Releases`).
- ریلیز **`xtel-56`** با چهار asset: `Xtel-arm64-v8a.apk` (۴۵٬۵۰۰٬۵۱۹ بایت)،
  `Xtel-armeabi-v7a.apk` (۴۵٬۰۳۷٬۶۷۹ بایت)، `Xtel-patch.zip` (۳۰۳٬۶۸۴ بایت) و `xtel-release.yml`.
- `sha256` فایل `Xtel-arm64-v8a.apk` این ریلیز با همین فایل از `xtel-55` متفاوت است
  (`ba39b04a…` در برابر `391176e0…`)، پس asset واقعاً بیلد تازه است، نه فایل قبلی.
- گام‌های `Apply Xtel patches`، `Preflight` و `com.xtel.app` در CI سبز بودند؛ ران روی همان
  کامیت قفل‌شدهٔ upstream (`ac44f6f`) اجرا شد.

## باقی‌مانده / ادعا

- **کامپایل اندروید در این محیط ممکن نیست** (SDK/NDK نیست). تنها سنجهٔ واقعی، ران Actions است؛
  نتیجه در همین ریلیز/مرحلهٔ بعد ثبت می‌شود.
- **تأیید بصری مالک: `not run`.** هیچ‌کدام از هشت مورد ✅ نمی‌شود تا APK تازه (`xtel-56`)
  نصب و دیده شود؛ سقف ادعا برای این مرحله `build verified` است.
- موارد ۴، ۱۱، ۱۳ و ۱۷ در `CHECKLIST.md` همچنان 🟡 می‌مانند (تأیید بصری مالک لازم است).
