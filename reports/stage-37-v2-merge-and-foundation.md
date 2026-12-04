# stage-37 — ادغام دستورالعمل v2 در همین فورک

تاریخ: ۲۰۲۶-۱۲-۰۴ · پایه: `7f64d43` · ریلیز پایه: `xtel-54`

## چه چیزی ادغام شد

دستورالعمل v2 (مخزن تازهٔ `Sadra-ssj/Xtel-v2`) قابل اجرا نبود: ساخت مخزن و نوشتن secret از این
محیط شدنی نیست (`gh` نیست، توکن نیست، `POST /user/repos` = 401، `cloud_git` فقط روی
`Sadra-ssj/Xtel`). به‌جای توقف، همان بخش‌هایی که به مخزن تازه وابسته نیستند در همین فورک اجرا شدند:

1. **`docs/XTEL_MASTER_SPEC.md`** — سند واحد فرمان: ادغام ۲۰ مورد PDF + میلمایل‌های M0…M8،
   صف واحد، دروازه‌های کیفیت، مرزهای محیط.
2. **بنیان `com.xtel.*` وارد بیلد شد.** چهار فایل از درخت آمادهٔ `v2/` به
   `patch_files/files/com/xtel/` منتقل و با بند تازهٔ `B9b` در `apply_patches.py` به
   `TMessagesProj/src/main/java/com/xtel/…` کپی می‌شوند:
   - `com.xtel.core.XtelSettings` — مالک واحد تنظیمات (ghost، layout و sort هر فولدر، تب،
     تمام‌عرض، نسخهٔ آیکون) با setterهای ایدمپوتنت و رویداد.
   - `com.xtel.core.XtelEvents` — شناسه‌های رویداد از `900_000` تا با شناسه‌های تلگرام تصادم نکنند.
   - `com.xtel.design.XtelDimens` — عددهای §6.
   - `com.xtel.ghost.XtelReadGuard` — نگهبان مرکزی read-side-effect با شمارندهٔ تودرتو.
3. **نگهبان در نقطهٔ واقعی وصل شد:** `XtelGhostPreview.showPreview` اکنون
   `XtelReadGuard.enterPreview()` می‌زند و خروج را روی `setOnDismissListener` می‌گذارد. شمارنده
   تودرتو است، پس دو پیش‌نمایش هم‌زمان یکدیگر را خنثی نمی‌کنند و بستن با سوایپ/back/دکمهٔ
   Open chat همه از یک مسیر آزاد می‌شود.

4. **درخت موقت `v2/` جمع شد.** هیچ نسخهٔ دوگانهٔ کد در مخزن نماند: کد به `patch_files/files/com/xtel/`
   منتقل شد و اسنادش به مسیرهای دائمی `docs/UPSTREAM.md`، `docs/BRAND.md`، `docs/HOOKS.md`،
   `docs/XTEL_V2_MATRIX.md` و `docs/v2-template/xtel-v2-release.yml`.

## چه چیزی عوض **نشد** (عمدی)

- Ghost فعلی هنوز از `XtelChatFolders.ghostMode` خوانده می‌شود؛ مهاجرت به `XtelSettings` با
  fallback روی کلید قدیمی، مرحلهٔ بعد و با بررسی است. تغییر کورکورانه، تنها تنظیمی را که کاربر
  روی گوشی دارد از دست می‌داد.
- هیچ سری از `com.xtel.*` هنوز gate هیچ مسیر read نیست؛ بنابراین «Ghost کامل» ادعا نمی‌شود.
- مورد ۱۹ شروع نشد و دست‌نخورده در صف است.

## بررسی‌های اجراشده

| بررسی | نتیجه |
|-------|-------|
| `javalang` روی ۴ فایل تازهٔ `com/xtel/**` و `XtelGhostPreview.java` | ok |
| `apply_patches.py` روی کلون تازهٔ `ac44f6f…` | `ALL PATCHES APPLIED` |
| `make_zip.py` + `--check` | `60 entries`, `up to date` |
| کامپایل اندروید | `not run` — SDK/NDK در این محیط نیست؛ سنجهٔ واقعی ران Actions است |
| اجرای روی گوشی / تأیید بصری | `not run` — کار مالک |

## ریسک‌ها و کمینه‌سازی

- `setOnDismissListener` روی `AlertDialog` تلگرام (که از `Dialog` ارث می‌برد) در دسترس است؛
  بی‌خطرترین نقطهٔ آزادسازی was dismiss که در همهٔ مسیرهای بستن اجرا می‌شود.
- کلاس‌های `com.xtel.*` بدون وابستگی به upstream جز `ApplicationLoader` و `NotificationCenter`
  (هر دو در `ac44f6f…` تأیید شد: خط ۵۷ و خطوط ۴۵۲/۶۰۴) نوشته شده‌اند.

## نتیجهٔ بیلد

- ران `47433120502` روی کامیت `254e909` (پوش‌شده روی `7f64d43`): **success** — هر سه job
  (`Release arm64-v8a`، `Release armeabi-v7a`، `Publish to Releases`).
- ریلیز **`xtel-55`** (2026-12-04T23:15:35Z) با چهار asset:
  `Xtel-arm64-v8a.apk` (45,500,519 B)، `Xtel-armeabi-v7a.apk` (45,037,679 B)،
  `Xtel-patch.zip` (298,840 B)، `xtel-release.yml` (20,181 B).
- معنی این نتیجه: `com.xtel.core.XtelSettings`، `com.xtel.core.XtelEvents`،
  `com.xtel.design.XtelDimens`، `com.xtel.ghost.XtelReadGuard` واقعاً در APK کامپایل شدند و
  `XtelGhostPreview` با `enterPreview`/`exitPreview` روی `setOnDismissListener` بیلد می‌شود.
- **اجرا نشده:** تست کارکرد guard روی دستگاه (هیچ read-side-effect هنوز gate نشده)، و تأیید بصری
  مالک روی `xtel-55`. پس وضعیت «در بیلد» است، نه «کار می‌کند».
