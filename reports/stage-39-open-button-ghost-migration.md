# stage-39 — Open button kept (small/minimal), Ghost migration to XtelSettings, ghost icon toggle

تاریخ: 2026-12-05
کامیت: (پس از کامیت ثبت می‌شود)
ریلیز: در انتظار ران Actions

## کار انجام‌شده

### ۱. دکمهٔ «Open» ربات (پاسخ به بازبینی مالک)
- بند ۳۵ stage-38 که `allowBotOpenButton` را در سبک لیست Xtel غیرفعال می‌کرد، برداشته شد؛ دکمهٔ «Open» همچنان نشان داده می‌شود.
- در سبک لیست، پیل کوچک‌تر (padding ۹dp به‌جای ۱۳dp، ارتفاع ۲۴dp به‌جای ۲۸dp) و به‌اندازهٔ `LIST_EYE_DP + 14dp` به چپ چشم پیش‌نمایش جابه‌جا شد تا روی چشم نیفتد. در سبک معمولی تلگرام رفتار قبلی حفظ شد.

### ۲. مهاجرت Ghost Mode به `XtelSettings` (نوبت ۲ صف واحد)
- `XtelSettings.isGhost/setGhost` حالا مالک تنها هستند. کلید قدیمی `xtel_ghost_mode` در main settings به‌عنوان fallback خوانده و در اولین خواندن به فایل جدید مهاجرت می‌کند؛ نوشتن به هر دو کلید می‌رود تا بیلد مخلوط اختلاف نکند.
- `XtelChatFolders.ghostMode/setGhostMode` به `XtelSettings` واگذار شدند (سازگاری با کدهای قدیمی).
- `XtelReadGuard.suppressed(account)` اکنون از `XtelSettings.isGhost` استفاده می‌کند (پیش‌تر هم همین بود، ولی حالا منبع واحد است).
- `XtelSettingsActivity` و منوی سه‌نقطه از `XtelSettings` می‌خوانند/می‌نویسند.

### ۳. نماد Ghost در نوار بالا — toggle و مخفی‌سازی کامل
- `XtelGhostGlyph` فیلد `active` و `setActive(boolean)` گرفت: چشم‌ها صورتی وقتی Ghost Mode فعال است و مشکی وقتی غیرفعال.
- دکمهٔ Ghost در نوار بالا حالا همیشه (اگر مخفی نشده باشد) نشان داده می‌شود و با لمس، Ghost Mode را روشن/خاموش می‌کند و رنگ چشم‌ها را به‌روز می‌کند.
- تنظیم جدید `showGhostIcon` (پیش‌فرض روشن) در `XtelSettings` + ردیف در Xtel Settings + ردیف «Ghost icon» در منوی سه‌نقطهٔ بالا: وقتی خاموش شود، نماد Ghost کاملاً از نوار بالا محو می‌شود.
- `XtelGhostPreview` همچنان تنها مصرف‌کنندهٔ `XtelReadGuard.enterPreview/exitPreview` است.

## بررسی انجام‌شده
- `ALL PATCHES APPLIED` روی کلون تازهٔ `ac44f6f`.
- `javalang` (tokenizer + parser) سالم روی `DialogCell`، `DialogsActivity`، `XtelSettingsActivity`، `XtelChatsScreen`، `XtelChatFolders`، `XtelGhostGlyph`، `XtelSettings`.
- `python3 patch_files/make_zip.py` + `--check`: `up to date` (۶۰ ورودی).
- مارکر خط ۲ ورک‌فلو به `stage 39` بامپ شد.
- کامپایل اندروید در این محیط ممکن نیست؛ نتیجهٔ واقعی از ران Actions.

## باقی‌مانده
- تأیید بصری مالک روی APK تازه (Open pill کوچک، چشم Ghost صورتی/مشکی، مخفی‌سازی از نوار بالا).
- gate کردن مسیرهای read بیشتر (فعلاً فقط پیش‌نمایش) — در مراحل بعد.
- نوبت ۳ صف: مورد ۱ (آیکون‌ها/سه نسخهٔ رنگی).
- نوبت ۴ صف: مورد ۱۹ (سه اکشن ساختنی).