# ماتریس دستورالعمل v2 (نگاشت M0…M8)

این فایل ماتریس خواسته‌های دستورالعمل v2 را با وضعیت صادقانه نگه می‌دارد. صف معتبر و
دروازه‌های کیفیت در [XTEL_MASTER_SPEC.md](XTEL_MASTER_SPEC.md) است؛ جدول ۲۰ موردی PDF در
`CHECKLIST.md` ریشهٔ مخزن می‌ماند. کد ادغام‌شده: `patch_files/files/com/xtel/**`.
قالب ورک‌فلوی مخزن تازه (اجرا نشده): `docs/v2-template/xtel-v2-release.yml`.

وضعیت‌ها طبق §11 دستورالعمل: `not started` · `implemented` · `build verified` ·
`test verified` · `awaiting owner` · `owner approved` · `owner rejected` · `blocked`.

**هیچ ردیفی `owner approved` نیست و توسط عامل هم نمی‌شود.**

| ID | خواسته | وضعیت | یادداشت |
|----|--------|-------|---------|
| M0 | فورک پین‌شده، CI با امضای secret، بیلد پایه با نام/آیکون/پکیج Xtel | `blocked` | مخزن `Sadra-ssj/Xtel-v2` و سه secret وجود ندارد؛ ساخت مخزن از این محیط شدنی نیست |
| A1 | هواپیمای کاغذی کمی بزرگ‌تر و نوری در مرکز | `not started` | [IMG] برای بازطراحی لازم نیست؛ فقط جابه‌جایی/اندازه |
| A2 | نسخه‌های طلایی/برنزی/بنفش با هندسهٔ یکسان | `not started` | `activity-alias` |
| A3 | اسپلش هم‌رنگ نسخهٔ فعال، fade/scale، بدون تأخیر cold start | `not started` | |
| A4 | صورتی پیش‌فرض در همهٔ سطوح | `not started` | `#EA1E77` در `docs/BRAND.md` |
| A5 | رفع موتور تم: تم انتخابی روی همهٔ سطوح بدون ریست | `not started` | باید ریشه با ارجاع فایل/متد ثبت شود |
| A6 | بازطراحی مینیمال سراسری | `not started` | `XtelDimens` آماده است |
| B1 | ورود کامل صورتی | `not started` | |
| B2 | اسکن QR پروکسی با نمایش تأیید | `not started` | |
| B3 | سوییچ پروکسی در منوی اصلی | `not started` | |
| C1–C5 | نوار بالا، هم‌ترازی، گلیف روح، سوییچ‌ها در overflow، سرچ بدون تداخل | `not started` | |
| C6–C9 | تب فولدر جمع‌وجور، دو حالت، نام کنار عنوان، خانوادهٔ آیکون | `not started` | |
| C10–C11 | sort «پربازدید+آخرین باز» و «تازه‌ترین پیام» | `not started` | منطق اثبات‌شده در نسخهٔ قدیمی موجود است |
| C12–C13 | لیست بدون snippet، عنوان وسط، پیش‌نمایش ۵ پیامی مستقل | `not started` (v2) | در نسخهٔ قدیمی `build verified` است (ریلیز `xtel-54`) |
| C14–C17 | گرید ۴/۵ ستونی، بج، پیش‌نمایش ۲۰ پیامی، رفع clipping | `not started` (v2) | دیتای نسخهٔ قدیمی: `build verified` |
| C18 | پیش‌نمایش بدون هیچ read/played/typing | `not started` | `XtelReadGuard` نوشته شده؛ تست ابزارمند لازم است |
| D1–D3 | ghost: بدون read/typing/online، یک وضعیت مشترک، صداقت دامنه | `not started` | `XtelSettings.isGhost` نوشته شده |
| E1–E7 | پیام تمام‌عرض، bidi، منوها، نوار انتخاب، شیت فوروارد، ابزار فرمت، overflow چت | `not started` | E3/E4/E6/E7 نیازمند [IMG] |
| F1–F5 | Favourites به‌عنوان فولدر واقعی و مستقل | `not started` | |
| G1–G2 | Drawer و صفحهٔ واحد Xtel Settings | `not started` | |
| H1–H4 | رفع بازگشت draft، ممیزی ۲۰ مورد، Play Protect صادقانه | `not started` | |

## آنچه در این چت آماده شده (نه بیشتر)

- `app/src/main/java/com/xtel/core/XtelSettings.java` — مالک واحد تنظیمات، کلیدها و رویدادها.
- `app/src/main/java/com/xtel/core/XtelEvents.java` — شناسه‌های رویداد بالای بازهٔ تلگرام.
- `app/src/main/java/com/xtel/design/XtelDimens.java` — عددهای طراحی §6.
- `app/src/main/java/com/xtel/ghost/XtelReadGuard.java` — نگهبان مرکزی side-effect خواندن.
- `docs/UPSTREAM.md`، `docs/BRAND.md`، `docs/HOOKS.md`، `docs/CHECKLIST.md` (همین فایل).
- `.github/workflows/xtel-v2-release.yml` — قالب بیلد دوتایی ABI با امضای secret؛ **هرگز اجرا نشده**.

این فایل‌ها فقط از نظر سینتکس Java و YAML بررسی شده‌اند؛ نه کامپایل شده‌اند و نه بیلد.
