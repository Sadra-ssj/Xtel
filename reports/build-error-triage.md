# تریاژ خطای بیلد — 2026-11-29

بیلدِ stage-09 (کامیت `50b5911`، marker `stage 3b`) در Actions «Failure» شد.
با اسکرین‌شات‌های خود اجرا، علت قطعی شد: **کد مشکل ندارد و بیلد سالم است**؛ فقط job آخر
(`Publish to Releases`) اصلاً شروع نشده چون حساب GitHub اجازهٔ اجرای آن را نداده.

## چرا؟ (از خود صفحهٔ اجرا)

| مشاهده | معنی |
|--------|------|
| `Matrix: build` → «2 jobs completed» | هر دو ABI (`armeabi-v7a` و `arm64-v8a`) با `assembleAfatRelease` **موفق** ساخته شدند |
| Total duration `2h 4m 54s`، Artifacts `4` | چهار artifact تولید شده (APK/AAB + mapping هر دو ABI) |
| فقط `Publish to Releases` قرمز، با `2s` | این job حتی استارت نشده |
| Annotation: «The job was not started because recent account payments have failed or your spending limit needs to be increased.» | محدودیت پرداخت/سقف هزینهٔ GitHub Actions |

پس هیچ‌کدام از سه احتمال قبلی (عدم‌تطبیق پچ، OOM/timeout لگ، شکست keystore/secret) رخ نداده است.
بررسی‌های ایستای قبلی هم همین را تأیید کرده بود: پچ روی master امروز تا `ALL PATCHES APPLIED` می‌رود و زیپ با `patch_files/` همگام است.

## کاری که لازم است (سمت کاربر، نه کد)

1. **همین حالا APK را بگیر:** Actions → همان run (#14) → پایین صفحه → `Artifacts` →
   `release-armeabi-v7a` و `release-arm64-v8a` را دانلود کن. این‌ها همان بیلد سالم stage-09 هستند.
2. **برای اینکه «Publish to Releases» هم اجرا شود:** GitHub → Settings → Billing & plans →
   سقف Spending limit را بالا ببر یا پرداخت معوق را تسویه کن. بعد از آن، فقط با bump شدن marker
   ورک‌فلو، اجرای بعدی Release را هم می‌سازد.
3. **نیازی به تغییر کد یا بیلد مجدد نیست** — بیلد فعلی سالم است و دوباره‌گرفتنش فقط ۲ ساعت وقت می‌برد.

## بررسی‌های ایستایی که قبلاً انجام شد (برای مرجع)

| بررسی | نتیجه |
|-------|-------|
| کلون تازهٔ `DrKLO/Telegram` (master، `5fc363d`، 2026-11-29 21:00 +0400) | ✅ سالم، با ساب‌ماژول‌ها |
| `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` | ✅ تا `ALL PATCHES APPLIED` بدون هیچ عدم‌تطبیق |
| همگامی `Xtel-patch.zip` با `patch_files/` | ✅ ۴۷ فایل، `diff -r` بدون اختلاف |
| نمادهای جاوا که پچ اضافه می‌کند (`BaseFragment.useSimpleActionBar`, `getListViewForSimpleGlass`, `isSupportEdgeToEdge`, `simpleActionBar` از نوع `SimpleActionBar`) | ✅ همه در upstream همان کامیت وجود دارند |
| `SimpleActionBar.setBackButtonImage/setTitle/setActionBarMenuOnItemClick` | ✅ موجود |
| `RecyclerListView.setSections`, `setSectionsDrawBackground`, `Holder(View)`, `SelectionAdapter` | ✅ موجود |
| `TextSettingsCell.setCanDisable`, `TextCheckCell.setTextAndCheck`, سازنده‌های `HeaderCell`/`TextInfoPrivacyCell` | ✅ موجود |
| `R.string.SelectAll` | ✅ در `values/strings.xml` (خط ۶۴۷۸) |
| `ChatActivity.addToSelectedMessages(MessageObject, boolean)`، `selectedMessagesIds`، `messages`، `dialog_id` | ✅ موجود |
| `SettingCell.Factory.of(id, top, bottom, icon, title, value)` با id `100` | ✅ امضای درست؛ `case 100` تکراری نیست |
| منابع: `xtel_menu`, `xtel_menu_settings`, `xtel_select_all`, `loading_animation`, `outline_shield_plain_24`, `mipmap/ic_launcher(_round)` | ✅ همه موجود |

## نکتهٔ بعدی

متن کامل `Xtel_Requirements.pdf` این بار خوانده شد؛ جزئیات موارد ۴، ۵، ۶، ۸، ۹، ۱۴، ۱۵، ۱۷ و ۱۸
(که قبلاً «در دست نیست» علامت خورده بودند) حالا در `CHECKLIST.md` و `reports/BACKLOG.md` استفاده می‌شوند.
