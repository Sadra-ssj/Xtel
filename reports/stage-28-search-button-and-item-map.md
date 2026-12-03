# stage-28 — تطبیق ۲۰ سطر با متن خوانا + رفع باگ کادر سرچ روی سه‌خط

- تاریخ: 2026-12-03
- کامیت: کامیت جاری روی `main` (پس از `c843fe6`)
- موارد چک‌لیست: ۱۱ (رفع باگ)، ۱۸ (اصلاح نگاشت)، ۱۹ (اصلاح نگاشت)، ۸ و ۲۰ (پیوسته)
- پچ: بند ۳۲ در `patch_files/apply_patches.py`
- سند تازه: `docs/Xtel_new_patch_20_items.txt`

## ۱) چرا این مرحله

کاربر متن ۲۰ مورد را دوباره فرستاد تا اگر در استخراج از PDF «مشکلی و ناخوانایی» بود از
همان‌جا بازبینی شود و بعد کار ادامه پیدا کند. لایهٔ متنی PDF با حروف presentation-form و برعکس
ذخیره شده بود (stage-27) و دو سطر را غلط نگاشته بود. اکنون متن خوانا در مخزن ذخیره شد و
هر ۲۰ سطر دوباره با آن تطبیق داده شد.

## ۲) متن خوانا (منبع تازه)

`docs/Xtel_new_patch_20_items.txt` — ۲۰ مورد به فارسی خوانا، با نام‌های لاتین
(`Sort`، `More & Last Seen`، `Grid`، `Ghost mod`، `Recent Actions`، …). از این پس مرجع
متن همین فایل است و `CHECKLIST.md` به آن لینک می‌دهد؛ دیگر لازم نیست کسی متن را از لایهٔ
برعکس PDF بازگردانی کند.

## ۳) دو نگاشت غلط که اصلاح شد

| سطر | نگاشت stage-27 (از PDF برعکس) | متن خوانای کاربر | تصمیم |
|-----|-------------------------------|-------------------|-------|
| ۱۸ | «منوی آواتار: Share / Copy / Direct Share» | «نوار ابزار فرمت‌بندی متن موقع نوشتن پیام (تصویر Plus)» | **اصلاح شد.** منوی آواتار از لیست ۲۴ سطری قدیمی آمده بود و هیچ پچی هم نداشت (`grep DirectShare/ClipData` در `apply_patches.py` → صفر). |
| ۱۹ | «گزینه‌های نقطهٔ سوم صفحه — متن مبهم» | «Recent Actions, Add Members, Add to Favorites, Add to Folder, Go to first message, Unmute, Boost Channel, Clear History» | **اصلاح شد.** این‌ها گزینه‌های سه‌نقطهٔ *صفحهٔ چت* هستند. |

بقیهٔ ۱۸ سطر با متن خوانا یکی بود و دست نخورد.

## ۴) مورد ۱۸ در واقع از قبل هست

در تلگرام ۱۳.۴.۳ نوار فرمت‌بندی متن وجود دارد:

- `EditTextCaption.makeSelectedBold/Italic/Mono/Strike/Underline/Spoiler`، `toggleStyleForSelection`،
  `makeSelectedUrl`، `makeSelectedQuote`، `makeSelectedDate`.
- `ChatActivityEnterView.updateFormatButton()` دکمهٔ ایموجی را در حالت «فرمت» می‌برد وقتی در
  کادر ارسال متنی انتخاب شده باشد؛ `toggleFormatOptions()` همان منو را با
  `ChatActivity.fillActionModeMenu(...)` می‌سازد (Bold، Italic، Mono، Strike، Underline، Link،
  Date، Quote، Regular).
- کلیدهای میان‌بر هم هست: `Ctrl+B/I/U/E/K` و `Ctrl+Shift+X/S/M/P`.

پس این مورد پچ Xtel لازم ندارد و در چک‌لیست 🟡 (تأیید بصری) شد، نه ❌.

## ۵) رفع باگ مورد ۱۱ (بند ۳۲)

**علت:** دکمهٔ سه‌خط Xtel یک `ImageView` مستقل است که مستقیم روی `ActionBar` با
`Gravity.LEFT` نشسته (بند ۱۸)، ولی `fragmentSearchField` هم فرزند همان `ActionBar` است و با
انیمیشن جست‌وجو روی کل نوار پهن می‌شود؛ نتیجه این بود که کادر سرچ روی دکمهٔ سه‌خط می‌رفت.

**پچ:**

1. فیلد `private android.widget.ImageView xtelMenuButton;` در `DialogsActivity`.
2. هنگام ساخت دکمه، `xtelMenuButton = xtelMenuItem;` ثبت می‌شود (خود دکمه دست‌نخورده می‌ماند،
   پس هیچ ردیف دیگری تغییر نمی‌کند).
3. در `onSearchFieldVisibilityChanged(boolean visible)` (همان‌جا که دکمهٔ برگشت هم محو می‌شود)
   دکمه با ۱۸۰ms محو و ۰٫۸۶ کوچک می‌شود و با بستن جست‌وجو برمی‌گردد؛ در حالت جست‌وجو
   `setEnabled(false)` می‌شود تا لمس نگیرد. اگر دکمه در حالت `onlySelect` مخفی باشد
   (`getVisibility() != VISIBLE`) هیچ‌وقت ظاهر نمی‌شود.

افکت کوتاه و نرم است (۱۸۰ms، `CubicBezierInterpolator.EASE_OUT_QUAD`) و هیچ گزینهٔ تلگرام
حذف نشد؛ رفتار جست‌وجوی خود تلگرام (view pager، فیلد شناور، دکمهٔ برگشت) دست نخورد.

## ۶) بررسی‌های انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون `DrKLO/Telegram`
  (`ac44f6f`، ۱۳.۴.۳) → `ALL PATCHES APPLIED` (۳۲ بند، بدون خطای تطبیق).
- `python3 -c "import javalang; ..."` روی `DialogsActivity.java` و بقیهٔ فایل‌های تغییریافته →
  پارس درست (بدون خطای سینتکس).
- `python3 patch_files/make_zip.py` و بعد `--check` → `up to date`.
- سه لنگر پچ (۳ نوار) در سورس ۱۳.۴.۳ یکتا هستند (`grep -c` = ۱ برای هر سه).

## ۷) باقی‌مانده

- **تأیید بصری** رنگ‌ها، اسپلش، دکمهٔ سه‌خط، محو شدنش هنگام جست‌وجو و برگشتنش — فقط با نصب
  APK جدید ممکن است.
- **مورد ۱۹** کد نوشته نشده؛ صف تازه با آن شروع می‌شود.

## ۸) مورد ۱۹ — ممیزی پیش از پیاده‌سازی (تلگرام ۱۳.۴.۳)

| گزینه | در تلگرام | تصمیم مرحلهٔ بعد |
|--------|-----------|------------------|
| Unmute | در هدر چت هست (`muteItem` با `msg_mute`/`msg_unmute`) | لازم نیست |
| Boost Channel | در هدر چت هست (`boosts` + `BoostingBoostChannelMenu`) | لازم نیست |
| Clear History | در هدر چت هست (`clear_history` / `ClearHistory`) | لازم نیست |
| Recent Actions | فقط `ChannelAdminLogActivity` از `ChatUsersActivity`/`ChatEditActivity` | وصل‌کردن در هدر برای ادمین |
| Add Members | فقط `ProfileActivity.openAddMember()` (`GroupCreateActivity` + `setDelegate2` → `addUsersToChat`) | همان بلوک در `ChatActivity` (`chatInfo`/`currentChat` موجودند) |
| Add to Favorites | **برای چت وجود ندارد** | باید روی فولدرهای آمادهٔ Xtel ساخته شود |
| Add to Folder | **برای چت وجود ندارد** (فقط داخل صفحهٔ فیلترها) | باید ساخته شود |
| Go to first message | **نه رشته دارد نه اکشن** | باید ساخته شود |

پس مورد ۱۹ «وصل‌کردن» نیست، ساختن چهار اکشن تازه است؛ در نوبت ۱ صف می‌ماند و
اول Recent Actions + Add Members (بی‌ریسک، فقط وصل) و بعد بقیه.
- کامپایل اندروید در این محیط ممکن نیست (SDK/NDK نیست)؛ فقط اعمال پچ + پارس + هم‌گامی زیپ سنجیده شد.
