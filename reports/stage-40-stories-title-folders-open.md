# stage-40 — پاسخ بازبینی جدید: عنوان Xtel در stories، جای فولدرها، شمارندهٔ کوچک، Open

**تاریخ:** 2026-12-05  
**کامیت:** جاری  
**ریلیز:** در انتظار ران Actions (`xtel-57`)  
**تأیید بصری:** not run

## کار انجام‌شده

- `patch_files/files/XtelChatsScreen.java`: `FOLDER_ICON_ONLY_DP` از ۳۶ به ۳۲ کاهش یافت تا ۱۱ فولدر در یک ردیف ۶ اینچی جا شوند.
- `patch_files/apply_patches.py`:
  - در `DialogStoriesCell.setTitleOverlayText`، عنوان به‌جای متن «Updating/Connecting...»، `currentTitle` می‌ماند (نماد وضعیت در ActionBar می‌ماند).
  - در `DialogsActivity.updateStoriesViewAlpha`، `updateXtelFolderTitle()` فراخوانی می‌شود تا نام فولدر باز و گلیف Ghost با وضعیت stories همگام بمانند.
  - شمارندهٔ فولدرهای glyph-only از نقطهٔ صورتی به عدد کوچک (۷dp) زیر گلیف تغییر کرد.
- مارکر ورک‌فلو به `stage 40` بامپ شد.
- زیپ بازسازی شد: ۶۰ ورودی، `up to date`.

## بررسی

- `ALL PATCHES APPLIED` روی کلون تازهٔ `/tmp/telegram_src` (۱۳.۴.x).
- `javalang` parse سالم روی `XtelChatsScreen.java`.
- `make_zip.py --check`: `up to date`.

## باقی‌مانده

- تأیید بصری مالک روی APK تازه: عنوان Xtel در stories، جای فولدرها، شمارندهٔ کوچک، منوی سه‌نقطه، دکمهٔ Open.
- نوبت‌های ۳ و ۴ صف (مورد ۱: آیکون‌ها، مورد ۱۹: سه اکشن ساختنی) دست‌نخورده.
- کامپایل اندروید در این محیط ممکن نیست.
EOF
echo done