# stage-06 — آیکون تب فولدرها، draft سرور، منوی کناری، نوار شناور

- **تاریخ:** 2026-11-29
- **کامیت:** `0df3031` — Stage 2: folder-tab glyphs, server draft cleanup, side menu, floating bar, bigger plane icon
- **وضعیت:** تمام‌شده — موارد ۱۵، ۱۶ و بخشی از ۱، ۱۷، ۱۸

## کار انجام‌شده

### ۱۵ — نماد اختصاصی فولدرها
- ۱۳ وکتور در `patch_files/files/folder_icons/`: `all`, `user`, `group`, `supergroup`, `channel`, `bot`, `owner`, `star`, `plain` + سه آیکون منو.
- `XtelFolderIcons.iconFor(account, DialogFilter)` نوع چت‌های فولدر و `DIALOG_FILTER_FLAG_*` و نام (مالک/ذخیره) را می‌خواند.
- `FilterTabsView`: فیلد `iconRes` روی `Tab`، اندازه‌گیری عرض `+dp(19)`، رسم با `PorterDuff` هم‌رنگ متن در `onDraw` و `onLayout`.

### ۱۶ — پاک‌سازی draft روی سرور
- `MessagesController.deleteDialog`: هنگام حذف کامل (`onlyHistory == 0`) هم `cleanDraft` محلی و هم `clearDraftOnServer` که `TL_messages_saveDraft` با متن خالی می‌فرستد.
- چت‌های رمزنگاری‌شده رد می‌شوند (سرور برایشان draft ندارد).

### ۱۷ — منوی کناری
- `XtelSideMenu`: آیکون اختصاصی (نه سه‌خط)، شیت گرد ۲۹۶dp، اسکریم، انیمیشن ورود ردیف‌ها، بستن با Back، ۸ ردیف.
- به‌صورت `ActionBarMenuItem` **سمت راست** اضافه شد، چون سمت چپ با وردمارک/تیتر تداخل داشت.

### ۱۸ — نوار انتخاب شناور
- `ActionBar.setActionModeFloating(true)`, مارجین ۸dp، گوشهٔ ۱۸dp با `ViewOutlineProvider` و `setClipToOutline`.

### ۱ — آیکون
- هواپیمای کاغذی بزرگ‌تر شد (عرض ۰٫۲۱۵) و ۲۵ فایل بازتولید شد.

## بررسی انجام‌شده
- پچ روی کلون `21f7d10` تا `ALL PATCHES APPLIED`.
- پارس سینتکس جاوا و اعتبار XML وکتورها.
- کامپایل اندروید انجام نشد.

## باقی‌مانده
- صفحهٔ `XtelSettingsActivity` ساخته نشد → `BACKLOG.md` B3.
- اکشن جدید در نوار انتخاب اضافه نشد → B4.
- سمت منو (چپ در PDF، راست در پیاده‌سازی) نیاز به تصمیم نهایی → B3.
