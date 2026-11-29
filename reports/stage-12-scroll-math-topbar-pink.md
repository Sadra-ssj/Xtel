# stage-12 — تکمیل ریاضی اسکرول، صورتی‌سازی کل تم، نماد وضعیت تازه و منوی چپ

- تاریخ: 2026-11-29
- کامیت: کامیت جاری روی `main` (پس از `1bd7a56`)
- موارد چک‌لیست: ۲ (D2)، ۱۲ (D7)، ۱۳ (D1، تکمیل)، ۱۷ (D5 + D7)
- پچ: بندهای ۲۷، ۲۸، ۲۹ در `patch_files/apply_patches.py` + فایل تازهٔ `patch_files/files/XtelStatusDrawable.java` + بازنویسی هدر `XtelSideMenu.java`

## ۱) ریاضی اسکرول: هیچ فضای مرده‌ای نماند (بند ۲۷)

در stage-11 فقط پنج نقطهٔ رزرو ارتفاع به `getSearchFieldHeightDp()` وصل شده بود. این مرحله بقیهٔ زنجیره را هم وصل کرد:

| محل | قبل | بعد |
|-----|-----|-----|
| `getMaxScrollYOffset()` | `fragmentSearchField.getVisibility() == VISIBLE ? dp(48) : 0` (کادر مخفی بود ولی `VISIBLE` می‌ماند) | `getSearchFieldHeightDp()` |
| `getActionBarFullHeight()` | `dp(SEARCH_FIELD_HEIGHT) * (1 - progress…)` | `getSearchFieldHeightDp() * (1 - progress…)` |
| `translateListHeight` (۲ جا: ورود/خروج حالت انتخاب) | `dp(… + SEARCH_FIELD_HEIGHT)` | `dp(…) + getSearchFieldHeightDp()` |
| `scrollAdditionalOffset` (۲ جا) | `dp(… + SEARCH_FIELD_HEIGHT) - finalTranslateListHeight` | `dp(…) + getSearchFieldHeightDp() - finalTranslateListHeight` |
| `canScrollDy` (کم و زیاد) | `≈ dp(SEARCH_FIELD_HEIGHT)` | `getSearchFieldHeightDp()` |
| `maxScrollYOffset` داخل درگ | `dp(SEARCH_FIELD_HEIGHT)` | `getSearchFieldHeightDp()` |
| `getTopOffset` (پرش به آیتم در Glass) | `dp(SEARCH_FIELD_HEIGHT)` | `getSearchFieldHeightDp()` |
| آفست بلور/تب‌های شناور | `dp(DialogsActivity.SEARCH_FIELD_HEIGHT)` | `getSearchFieldHeightDp()` |

نتیجه: با کادر سرچ بسته (حالت پیش‌فرض) همهٔ این مقادیر صفر می‌شوند، ردیف اول چت مستقیم زیر نوار می‌نشیند و با باز شدن جست‌وجو همان ارتفاع با انیمیشن برمی‌گردد. رفتار جست‌وجو (view pager، فیلد شناور) دست نخورده است تا قابلیت تلگرام خراب نشود.

## ۲) R2 / D2: آبی → صورتی در کل تم (بند ۲۸)

- تابع تازهٔ `Theme.xtelPinkifyColor(int)` هر رنگ با هیوی ۱۷۵ تا ۲۷۵ درجه، اشباع ≥ ۰٫۲۵ و روشنایی ≥ ۰٫۱۸ را برمی‌دارد و با همان اشباع/روشنایی در هیوی صورتی برند (`338°`) برمی‌گرداند.
- `Theme.xtelPinkifyBlueAccents(SparseIntArray)` روی جدول رنگ فعال اجرا می‌شود، دقیقاً بعد از `applyCalculatedArticleCodeColors` در `refreshThemeColors` — یعنی **هم تم روشن و هم تم شب**، چون هر دو از همین مسیر ساخته می‌شوند.
- چون دیالوگ‌ها و پاپ‌آپ‌های مجوز رنگ را از همین جدول می‌گیرند، `key_dialogButton`, `key_switchTrackChecked`, `key_checkbox`, `key_radioBackgroundChecked`, `key_progressCircle`, `key_inlineResult`, `key_dialogTextLink` و مشتقات accent هم صورتی می‌شوند؛ دیگر لازم نیست ده‌ها کلید را تک‌تک در `ThemeColors` عوض کنیم.
- شفافیت رنگ‌ها حفظ می‌شود (alpha جدا نگه داشته می‌شود) تا سایه‌ها و انتخاب‌ها شفاف بمانند.

## ۳) نماد وضعیت نوار بالا (بند ۱۲ + ۲۹)

`XtelStatusDrawable` جای `loading_animation` و `outline_shield_plain_24` را گرفت:

- **SPINNER:** هشت نقطهٔ رنگی (صورتی برند، ماژنتا، بنفش، صورتی روشن) روی یک حلقهٔ چرخان با دنبالهٔ محو و اندازهٔ نبض‌دار؛ رنگ‌ها ثابت‌اند و از تم تبعیت نمی‌کنند تا روی نوار سفید هم دیده شوند.
- **PROXY SHIELD:** سپر با گرادیان صورتی و قفل سفید داخلش، برای حالت «Connecting to Proxy».
- انیمیشن با `SystemClock.uptimeMillis()` و `invalidateSelf()` از داخل `draw` اجرا می‌شود، پس هیچ `ValueAnimator` بی‌پایانی ساخته نمی‌شود و با جدا شدن View از پنجره خودبه‌خود می‌ایستد (بدون نشتی حافظه).
- نام «Xtel» مثل قبل در همهٔ حالت‌ها سر جایش می‌ماند.

## ۴) دکمهٔ منو در سمت چپ + هدر پروفایل (D5 + D7)

- دکمهٔ سه‌خط از منوی سمت راست `ActionBarMenu` برداشته شد و به‌صورت یک `ImageView` با ripple در **سمت چپ** `ActionBar` اضافه شد (۴۸dp، مارجین ۲dp)؛ در حالت انتخاب مخفی می‌ماند و با انیمیشن حالت انتخاب محو می‌شود. کادر کناری همان‌طور از چپ باز می‌شود.
- `XtelSideMenu` حالا مثل Plus با هدر پروفایل شروع می‌شود: عکس گرد ۵۶dp (`BackupImageView` + `AvatarDrawable`)، نام کاربر، و `@username` یا شمارهٔ فرمت‌شده؛ کلیک روی هدر پروفایل را باز می‌کند. ردیف تکراری «My Profile» حذف شد تا دو ورودی برای یک صفحه نداشته باشیم.

## بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازهٔ `DrKLO/Telegram` (`5fc363d`) → `ALL PATCHES APPLIED` بدون خطا (هر ۲۹ بند).
- بررسی توازن آکولاد/پرانتز/براکت هفت فایل جاوای دست‌خورده (`DialogsActivity`, `Theme`, `ActionBar`, `ChatActivity`, `XtelSideMenu`, `XtelStatusDrawable`, `XtelSettingsActivity`) → سالم.
- امضای APIهای تازه با سورس خود مخزن چک شد: `AvatarDrawable.setInfo(int, TLRPC.User)`، `BackupImageView.setForUserOrChat/setRoundRadius`، `UserConfig.getCurrentUser(): TLRPC.User`، `PhoneFormat` در `org.telegram.PhoneFormat`، `ActionBar extends FrameLayout`، `LayoutHelper.createFrame(...)`.
- `Xtel-patch.zip` بازسازی شد: ۴۸ ورودی، `ZIP_DEFLATED` سطح ۹، هش هر ورودی با دیسک یکی است.
- بیلد: marker خط ۲ ورک‌فلو bump شد (`stage 5`).

## بررسی‌نشده / باقی‌مانده

- **کامپایل اندروید در این محیط ممکن نیست** (SDK/NDK نیست)؛ فقط اعمال پچ، توازن سینتکس، امضای API و هم‌گامی زیپ سنجیده شد.
- **تست بصری انجام نشده:** رنگ صورتی در تم شب، دیده‌شدن حلقهٔ نقطه‌ها روی نوار سفید، جای دکمه در گوشهٔ چپ، و هدر پروفایل فقط با نصب APK بیلد stage-12 قابل تأیید است.
- اگر جایی رنگ آبی **هاردکد** (نه از کلید تم) مانده باشد، با اسکرین‌شات همان صفحه در مرحلهٔ بعد نقطه‌زنی می‌شود.
- صف قفل‌شده دست نخورد: نوبت بعدی همچنان B5 → B8 → B9 → B10 → B6.
