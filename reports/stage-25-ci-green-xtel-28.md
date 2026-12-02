# stage-25 — بیلد `#28` سبز شد و ریلیز `xtel-28` منتشر شد

- **تاریخ:** ۲۰۲۶-۱۲-۰۲
- **موارد چک‌لیست:** ۴، ۵ (روی APK تازه، تأیید بصری مانده)
- **ران:** [`46847338671`](https://github.com/Sadra-ssj/Xtel/actions/runs/46847338671) روی `bc2c4b2` (کامیت رفع stage-24)

## نتیجهٔ واقعی

| گام | نتیجه |
|-----|--------|
| `Release armeabi-v7a` | **success** |
| `Release arm64-v8a` | **success** |
| `Publish to Releases` | **success** |

- ریلیز تازه: **`xtel-28`** (`xtel-28`، منتشر ۱۰:۲۵ UTC) با دو APK امضاشده:
  `Xtel-arm64-v8a.apk` (۴۴٬۹۷۶٬۰۰۳ بایت) و `Xtel-armeabi-v7a.apk` (۴۴٬۳۷۳٬۸۹۹ بایت).
- ریلیز قبلی `xtel-26` هنوز در `/releases/latest` دیده می‌شد چون ران stage-23 قرمز بود؛ حالا
  `latest` روی `xtel-28` است.

## بررسی انجام‌شده

- وضعیت ران و هر سه job از API خوانده شد (`status=completed`, `conclusion=success`).
- `releases/latest` خوانده شد: `xtel-28` با هر دو فایل.
- کد این مرحله عوض نشد؛ فقط نتیجهٔ بیلد ثبت شد (کامیت گزارش).

## باقی‌مانده

- **تأیید بصری** روی همین APK تازه (`xtel-28`) برای موارد ۴، ۵، ۹، ۲۰، ۲۲ — تأییدنشده.
- آیتم بعدی صف: **B10** (مورد ۶) — در [stage-26](stage-26-plus-message-details.md).
