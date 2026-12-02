# stage-23 — Grid layout, Ghost Mode and the folder name of an icon tab

- تاریخ: 2026-12-02
- کامیت: کامیت جاری
- وضعیت: پیاده‌شده در `patch_files/`؛ فقط تأیید بصری روی APK تازه مانده
- بر پایهٔ: ران `46768758411` روی `66db3f9` سبز شد و ریلیز `xtel-26` ساخته شد
  (arm64: ۴۴٬۹۷۶٬۲۸۸ بایت، armv7: ۴۴٬۳۷۴٬۱۸۴ بایت)

## خواستهٔ کاربر در این مرحله

1. **B9 / مورد ۵:** دو مدل چیدمان برای هر فولدر — List (رفتار تلگرام) و Grid
   (پروفایل مربعی، نام زیر تصویر، نشانگر تعداد پیام نخوانده) — و **Ghost Mode**:
   با زدن روی نماد پیام نخوانده تا ۲۰ پیام پیش‌نمایش داده شود، بدون Seen و بدون دو تیک؛
   Seen فقط با باز کردن کامل چت فعال شود.
2. **باگ:** در حالت تب‌های آیکونی، بعد از انتخاب یک تب، نام فولدر اشتباه در نوار بالا
   می‌ماند (فولدر ربات انتخاب شده بود ولی عنوان `Favourites` نوشته می‌شد).
3. **منوی سه‌نقطهٔ بالای صفحهٔ چت‌ها:** `Contacts`، `Calls` و `New Group` حذف شوند
   (Night Mode و Saved Messages بمانند).

## کار انجام‌شده

### ۱. رفع نام اشتباه فولدر در نوار بالا (ریشهٔ باگ ۲)

- ریشه: `updateXtelFolderTitle()` فقط هنگام بازسازی تب‌ها صدا زده می‌شد و در پایان سوایپ
  (لحظه‌ای که صفحهٔ تازه انتخاب می‌شود) هیچ‌وقت صدا زده نمی‌شد؛ پس عنوان روی مقدار قبلی
  می‌ماند.
- در `DialogsActivity`، در بلوک `if (progress == 1)` بعد از `updateUnreadOnlyBanner(true)`،
  حالا `updateXtelFolderTitle()` و `applyXtelLayoutMode()` هم صدا زده می‌شوند. نام کامل
  فولدر روی `Tab.title` دست‌نخورده می‌ماند (خواندهٔ TalkBack و حالت ویرایش) و در نوار بالا
  همان نام فولدر باز نوشته می‌شود؛ `All chats` عنوان برند Xtel را برمی‌گرداند.

### ۲. Grid به‌ازای هر فولدر

- `XtelChatFolders`: `LAYOUT_LIST` / `LAYOUT_GRID`، `layoutMode(account, filterId)` و
  `setLayoutMode(...)` در `mainPreferences` با خط‌های `id:mode:0` در `xtel_folder_layout`.
  پیش‌فرض `LAYOUT_LIST` است، پس تلگرام هیچ تغییری نمی‌بیند تا کاربر خودش Grid را بزند.
- منوی فولدر (`Sort`، `Mute for…`، «Show only folder icons») یک آیتم تازه گرفت:
  «Layout: grid» / «Layout: list» برای همان فولدر.
- `XtelGridView` (فایل تازه): یک `RecyclerView` با `GridLayoutManager` (۲ تا ۴ ستون بر
  اساس عرض صفحه)، هر خانه = پروفایل مربعی با گوشهٔ گرد (`BackupImageView.setRoundRadius`)،
  نام زیر تصویر در یک خط و بج نخوانده (صورتی، خاکستری برای بی‌صدا) روی گوشهٔ تصویر.
- برای اینکه دو چیدمان هیچ‌وقت با هم اختلاف پیدا نکنند، Grid ردیف‌های خود لیست را می‌خواند
  (`DialogsAdapter.getItemCount()` / `getItemViewType()` / `getItem()` با
  `VIEW_TYPE_DIALOG`) — همان ترتیب، همان فیلترها، همان پین‌ها. فقط سلول‌های دیالوگ به خانه
  تبدیل می‌شوند؛ سرستون‌ها و ردیف‌های خالی رد می‌شوند.
- List با `setVisibility(INVISIBLE)` پنهان می‌شود (حذف نمی‌شود) تا کشیدن برای رفرش و
  حرکت به آرشیو خراب نشوند؛ با برگشت به List دوباره همان لیست ظاهر می‌شود.
- تپ روی خانه = باز شدن همان چت با `ChatActivity` تلگرام (دو تیک و Seen مثل همیشه).

### ۳. Ghost Mode (پیش‌نمایش ۲۰ پیام بدون Seen)

- `XtelChatFolders`: کلید `xtel_ghost_mode` (پیش‌فرض خاموش) + `ghostMode()`/`setGhostMode()`.
- سوییچ تازهٔ «Ghost Mode» در `XtelSettingsActivity` با توضیح، زیر سوییچ Full-width؛
  صفحه حالا یک سکشن «Chats» هم دارد.
- `DialogCell`: ناحیهٔ رسم بج نخوانده در `xtelUnreadBadgeRect` ذخیره می‌شود و
  `xtelHitUnreadBadge(x, y)` می‌گوید تپ روی خود بج بود یا نه (بدون تغییر در رسم یا لمس لیست).
- `XtelGhostPreview` (فایل تازه): با تپ روی بج نخوانده (فقط وقتی Ghost Mode روشن است)،
  آخرین ۲۰ پیام از کش محلی خوانده و در یک شیت فقط‌خواندنی نشان داده می‌شوند (فرستنده، متن/مدیا
  و تاریخ). هیچ `markDialogAsRead` یا `readHistory` صدا زده نمی‌شود، پس Seen و دو تیک
  فعال نمی‌شوند و شمارندهٔ نخوانده هم پاک نمی‌شود؛ «Open chat» همان چت عادی را باز می‌کند و
  آن‌جاست که Seen فعال می‌شود. لود با `classGuid` مخصوص همین صفحه فیلتر می‌شود و پس از ۴ ثانیه
  یا خطا آزاد می‌شود. تپ عادی روی ردیف چت مثل قبل خود چت را باز می‌کند.

### ۴. منوی سه‌نقطهٔ صفحهٔ چت‌ها

- سه آیتم `Contacts`، `Calls` و `New Group` از منوی بالای سمت راست حذف شدند؛ همان‌ها از
  منوی کناری و دکمهٔ نوشتن در دسترس‌اند، پس حذفشان قابلیتی را از دست کاربر نمی‌گیرد.
  `Night Mode` و `Saved Messages` سر جای خودشان ماندند (هیچ گزینهٔ اصلی تلگرام حذف نشد).

## بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازهٔ
  `DrKLO/Telegram` (`378037a`، ۱۳.۴.۰) → **ALL PATCHES APPLIED** (۵۳ ورودی).
- `javalang` روی `XtelGridView.java`، `XtelGhostPreview.java`، `XtelSettingsActivity.java`،
  `DialogsActivity.java` و `DialogCell.java` → **parse ok**.
- `grep` تأیید کرد `applyXtelLayoutMode` پنج بار (تعریف + چهار صدا زدن) و
  `xtelHitUnreadBadge` در `DialogCell` هست؛ `xtelGridView` به `ViewPage` اضافه شد؛
  `msg_contacts`/`msg_calls`/`outline_groups_24` در `DialogsActivity` صفر بار ماند.
- `python3 patch_files/make_zip.py` → ۵۳ ورودی، `--check` → `up to date`.
- کامپایل/ساخت APK در این محیط ممکن نیست (SDK/NDK نیست)؛ صحت فقط با اعمال پچ + پارس سینتکس
  سنجیده شد و همین‌طور گزارش می‌شود.

## مانده (تأییدنشده)

- تأیید بصری روی APK تازه: خانه‌های مربعی و نام زیر تصویر، بج روی گوشه، سوییچ Layout در
  منوی فولدر، برگشت به List، و شیت Ghost Mode با تپ روی بج (و فعال‌نشدن Seen).
- اگر بیلد تازه خطا داد، لاگ `ci/gradle-*.tail.log` و `DEFECTS.md` به‌روز می‌شوند.
