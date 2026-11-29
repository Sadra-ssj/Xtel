# stage-09 — Xtel Settings، Select All، اصلاح alias آیکون

- **تاریخ:** 2026-11-29
- **کامیت:** کامیت جاری (پس از push)
- **موارد چک‌لیست:** ۳ (جزئی)، ۷، ۱۷، ۱۸

## کار انجام‌شده

### B3 — Xtel Settings (مورد ۷، ۱۷)
- `patch_files/files/XtelSettingsActivity.java` جدید: `BaseFragment` + `RecyclerListView` با `HeaderCell`/`TextCheckCell`/`TextInfoPrivacyCell` (الگوی AudioRecorderSettingsActivity).
- ردیف جدید در `SettingsActivity` با id `100` (رنگ صورتی + `xtel_menu_settings`) و handler در `onClick`.
- ردیف «Xtel Settings» در `XtelSideMenu` (بالای Settings) با همان آیکون.
- رشته‌های جدید: `XtelSettings`, `XtelSettingsInfo`, `XtelFullWidthMessages`, `XtelGhostMode`.

### B4 — Select All (مورد ۱۸)
- ثابت جدید `xtel_select_all = 74` در `ChatActivity`.
- وکتور `patch_files/files/xtel_select_all.xml`.
- آیتم در هر دو شاخهٔ `createActionMode` + handler در `onItemClick` که همهٔ پیام‌های بارگذاری‌شده را (تا سقف ۱۰۰) انتخاب می‌کند.

### B7 — alias آیکون (مورد ۳)
- در `AndroidManifest.xml`، alias `DefaultIcon` صریحاً `icon`/`roundIcon`/`label` گرفت.
- ردیف‌های Change Icon در این فورک وجود ندارد؛ برای تأیید کامل نیاز به تست روی گوشی.

## بررسی انجام‌شده
- پچ روی کلون تازهٔ `21f7d10` تا `ALL PATCHES APPLIED` رفت.
- پارس سینتکس جاوای `XtelSettingsActivity`, `XtelSideMenu`, `SettingsActivity`, `ChatActivity`, `ActionBar` با `javalang` سالم بود.
- XML وکتور `xtel_select_all.xml` اعتبارسنجی نشد با ابزار (فقط چشمی).

## باقی‌مانده
- B5 (مورد ۹ تمام‌عرض)، B6 (مورد ۸ کنسل دانلود)، B8 (مورد ۴ فولدرها/Sort/پرش)، B9 (مورد ۵ List/Grid + Ghost Mode)، B10 (مورد ۶ منوی Plus)، B11 (بازبینی نهایی).
- تصمیم نهایی سمت منو (چپ/راست).
- ~~جزئیات PDF برای موارد باقی‌مانده هنوز در دست نیست~~ — **اصلاح 2026-11-29:** متن PDF خوانده و در `docs/Xtel_Requirements.txt` ذخیره شد؛ جزئیات در `BACKLOG.md`.
- **نتیجهٔ بیلد این مرحله روی Actions:** ماتریس بیلد سالم (۲/۲ job، ۴ artifact)؛ تنها `Publish to Releases` به‌خاطر محدودیت پرداخت GitHub اجرا نشد. جزئیات: `build-error-triage.md`.
