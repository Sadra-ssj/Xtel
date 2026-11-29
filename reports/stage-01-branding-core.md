# stage-01 — پایهٔ برند Xtel

- **تاریخ:** 2026-11-28
- **کامیت:** `3e58786` — Stage 1 of the Xtel redesign: rocket badge icon, welcome splash, pink accent
- **وضعیت:** تمام‌شده

## کار انجام‌شده

| تغییر | فایل/محل | یادداشت |
|-------|-----------|---------|
| پکیج مستقل `com.xtel.app` | `app/build.gradle` و `google-services.json` | تا در کنار تلگرام نصب شود؛ بدون ثبت پکیج در `google-services.json` بیلد شکست می‌خورد |
| نام برنامه `Xtel` | `strings.xml` همهٔ زبان‌ها + `TelegramVersion` = `Xtel for Android %1$s` | مورد ۳ |
| وردمارک | فونت `special_elite.ttf` + `XtelLogoDrawable` | لیست چت، ورود، هدر استوری — مورد ۱۲ |
| اسپلش خوش‌آمد | `XtelWelcomeView` | «Welcome to Xtel» با fade/rise و Overshoot و بعد کنار رفتن — مورد ۲ |
| رنگ صورتی | `ThemeColors` (اکشن‌ها، لینک، پیشرفت ورود) | `0xffe91e78` / تیره `0xffd1146a` |
| خط سازنده | فوتر تنظیمات | `Distributed by Sadra-ssj` |
| ABI محدود | `abiFilters` | فقط `arm64-v8a` و `armeabi-v7a` |

## بررسی انجام‌شده
- پچ روی کلون تازه اعمال شد و تا `ALL PATCHES APPLIED` رفت؛ پارس سینتکس جاوای فایل‌های جدید سالم بود.
- کامپایل اندروید انجام نشد (SDK/NDK در محیط نیست).

## باقی‌مانده در این مرحله
- آیکون اولیه راکت بود؛ در stage-02 بازطراحی شد.
- QR پروکسی روی صفحهٔ خوش‌آمد اضافه نشد → بعداً در `BACKLOG.md` → B2.
