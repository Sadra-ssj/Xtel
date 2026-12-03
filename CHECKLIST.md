# Xtel — چک‌لیست ۲۰ مورد (منبع: `Xtel new patch.pdf`، ۲۰۲۶-۱۲-۰۳)

این فایل **تنها مرجع وضعیت** است. منبع حقیقت: پیوست `Xtel new patch.pdf` (۲۰ مورد شماره‌دار).
لیست‌های قبلی (۱۸/۲۴ سطری) طبق پروتکل منسوخ‌اند؛ ستون «نگاشت» فقط برای پیدا کردن تاریخچهٔ
پچ‌ها نگه داشته شده است.

- شاخه: `main` · آخرین ریلیز سبز: `xtel-28` (ران `46847338671`)
- گزارش این بازنویسی: [reports/stage-27](reports/stage-27-pdf20-audit-and-replan.md)
- گزارش مراحل: [reports/PROGRESS.md](reports/PROGRESS.md) · صف: [reports/BACKLOG.md](reports/BACKLOG.md)
- متن خوانای ۲۰ مورد (مرجع متن): [docs/Xtel_new_patch_20_items.txt](docs/Xtel_new_patch_20_items.txt)
- متن دائمی ۱۸ موردی قدیمی (تاریخی): [docs/Xtel_Requirements.txt](docs/Xtel_Requirements.txt)

> **قاعدهٔ طلایی:** هیچ سطری ✅ نمی‌شود مگر (۱) کدش در `patch_files/` باشد، (۲) پچ روی کلون
> تازه تا `ALL PATCHES APPLIED` برود و (۳) گزارش مرحله‌اش ثبت شود. تأیید بصری روی گوشی
> جدا است: در ستون «مانده» نوشته می‌شود و وضعیت ✅ نمی‌شود.

> **دربارهٔ متن PDF:** لایهٔ متنی PDF با حروف presentation-form و برعکس ذخیره شده؛ عنوان هر سطر
> از کلیدواژه‌های قطعی همان خط ساخته شده و شاهدِ متنی در [reports/stage-27](reports/stage-27-pdf20-audit-and-replan.md)
> آمده است. شماره‌گذاری ۲۰ مورد قطعی است. **متن خوانای کاربر** در
> [docs/Xtel_new_patch_20_items.txt](docs/Xtel_new_patch_20_items.txt) ذخیره شد و در stage-28
> سطرها با آن تطبیق داده شدند (سطر ۱۸ که «منوی آواتار» ثبت شده بود، در متن خوانا نوار
> فرمت‌بندی است و اصلاح شد).

راهنمای وضعیت: ✅ در بیلد · 🟡 ناقص/تأیید بصری مانده · ❌ شروع نشده · ⛔ از داخل اپ شدنی نیست

## جدول اصلی (۲۰ سطر)

| # | خواستهٔ PDF | وضعیت | نگاشت | مانده |
|---|-------------|-------|-------|-------|
| ۱ | آیکون اپ: هواپیمای کاغذی، بزرگ‌تر و کمی عقب‌تر به وسط، در همهٔ آیکون‌ها + نسخه‌های بنفش/برنزی/طلایی در تنظیمات | 🟡 | ۱ + ۲۳ | آیکون پایه در بیلد (`patch_files/files/icons/`)؛ **اندازه/جای هواپیما در همهٔ نسخه‌ها و سه نسخهٔ رنگی (**`activity-alias` **+ گرادیان) مانده؛ تأیید بصری** |
| ۲ | «Welcome to Xtel»، ورود شماره، اسکن QR پروکسی، صورتی، افکت نرم، آبی‌ها→صورتی | 🟡 | ۲ | `XtelWelcomeView` + QR روی اسپلش + `Theme.xtelPinkifyBlueAccents` در بیلد؛ تأیید بصری روی APK مانده |
| ۳ | Sort «More & Last Seen» در هر فولدر، بج/چیدمان صفحه، لنگر لیست هنگام پیام تازه | 🟡 | ۴ | `XtelChatFolders` + `DialogFilter.includesDialog` + لنگر لیست در بیلد؛ تأیید بصری مانده |
| ۴ | List + Grid (پروفایل مربعی، بج نخوانده) و Ghost Mode (پیش‌نمایش بدون Seen) | 🟡 | ۵ | `XtelGridView` + `XtelGhostPreview` + سوییچ Layout در بیلد؛ تأیید بصری مانده |
| ۵ | گزینه‌های منوی پیام از Plus Messenger (موارد غیرتکراری تلگرام) | 🟡 | ۶ | «Message details» (`OPTION_XTEL_MESSAGE_DETAILS`) در بیلد؛ «Forward without quoting»/«Edit before forwarding» مانده (وابسته به مسیر فوروارد/ادیتور) |
| ۶ | صفحهٔ «Xtel Settings» با گزینه‌های کاربردی اختصاصی | 🟡 | ۷ | `XtelSettingsActivity` + ردیف id 100 در تنظیمات؛ محتوا حداقلی (Full-width، Ghost، Layout) و باید کامل‌تر شود |
| ۷ | پیام‌های تمام‌عرض (متن/عکس/ویدئو/لینک/فایل) با عرض یکسان + کنترل‌ها سرجا | 🟡 | ۹ | `XtelFullWidth` یک منبع عرض + `tools/check_full_width.py` ۲۵/۲۵؛ تأیید بصری روی APK مانده |
| ۸ | طراحی مینیمال و حرفه‌ای، افکت نرم و کوتاه، بدون حذف/تداخل با گزینه‌های اصلی | 🟡 | ۱۰ | پیوسته در هر مرحله بازبینی می‌شود؛ تأیید بصری با APK |
| ۹ | نصب APK بدون صفحهٔ اسکن Google Play Protect | ⛔ | ۱۱ | از داخل اپ شدنی نیست (سیستم/Play Store)؛ پذیرفته شد |
| ۱۰ | نام «Xtel» ثابت در نوار بالا + گلیف وضعیت (نقطهٔ چرخان/سپر) جای متن وضعیت | ✅ | ۱۲ | `XtelLogoDrawable` + `XtelStatusDrawable` + بند ۲۰ `apply_patches.py` |
| ۱۱ | چیدمان سمت چپ (خط ۳ / دکمهٔ منو در چپ نوار بالا) و رفع باگ رفتن کادر سرچ روی سه‌خط | ✅ | ۱۳ و ۱۷ | دکمهٔ سه‌خط و کادر هر دو چپ (stage-12)؛ **تداخل کادر سرچ با دکمه در stage-28 رفع شد** (بند ۳۲: دکمه با بستن/بازکردن جست‌وجو نرم محو و برگردانده می‌شود و در حالت جست‌وجو لمس نمی‌گیرد)؛ تأیید بصری مانده |
| ۱۲ | شیت فوروارد با انتخاب سریع Chat Folder + چیپ عکس/فایل | ✅ | ۱۴ | `XtelForwardSheet` + `folderId` در دو مسیر فوروارد |
| ۱۳ | فولدرهای آماده: User/Group/Supergroup/Channel/Bot/Favorite/Owner | 🟡 | ۲۲ | هفت ردیف در `FiltersSetupActivity`؛ بج نخواندهٔ سه فولدر باریک‌شده از سرور می‌آید (محدودیت واقعی) + تأیید بصری |
| ۱۴ | چت حذف‌شده به‌خاطر Draft برنگردد | ✅ | ۱۶ | `cleanDraft` + `clearDraftOnServer` در `MessagesController.deleteDialog` |
| ۱۵ | منوی کناری با آیکون اختصاصی، افکت نرم، گزینه‌های مفید | ✅ | ۱۷ | `XtelSideMenu` (شیت گرد از چپ، انیمیشن ردیف‌ها) |
| ۱۶ | بازطراحی منوی Select پیام (کانال/چت شخصی) + اکشن‌های کاربردی تازه | 🟡 | ۱۸ | نوار شناور + `Select All` (id 74) در بیلد؛ اکشن‌های تازهٔ بیشتر مانده |
| ۱۷ | Folders: چیدمان List/Grid، پیش‌نمایش ۵ پیامی، جابه‌جایی/لنگر، کیفیت بصری | 🟡 | ۴ و ۵ | Layout هر فولدر + Grid + Ghost (۲۰ پیام) در بیلد؛ «۵ پیام» و اکشن‌های تازهٔ نخوانده مانده |
| ۱۸ | نوار ابزار فرمت‌بندی متن موقع نوشتن پیام (تصویر Plus) | 🟡 | — | **از خود تلگرام ۱۳.۴.۳ هست** (انتخاب متن در کادر ارسال → دکمهٔ فرمت → Bold/Italic/Mono/Strike/Underline/Link/Date/Quote/Regular در `EditTextCaption` + `fillActionModeMenu`)؛ پچی لازم نیست، فقط تأیید بصری روی APK مانده |
| ۱۹ | گزینه‌های سه‌نقطهٔ صفحهٔ چت: Recent Actions / Add Members / Add to Favorites / Add to Folder / Go to first message / Unmute / Boost Channel / Clear History | ❌ | — | Unmute، Boost Channel و Clear History از قبل در هدر چت هستند. **بقیه در هدر چت نیستند** و ممیزی ۱۳.۴.۳ نشان داد: Recent Actions فقط در `ChatUsersActivity`/`ChatEditActivity` (`new ChannelAdminLogActivity(currentChat)`) و Add Members فقط در `ProfileActivity` (`GroupCreateActivity` + `addUsersToChat`) هست؛ **Add to Favorites، Add to Folder و Go to first message برای چت اصلاً در تلگرام نیستند** و باید ساخته شوند (نه فقط وصل) |
| ۲۰ | نگهداری فورک Xtel: آپدیت، اصلاح باگ، بازبینی، مقایسه با نسخهٔ اصلی، نگه‌داشتن آپشن‌ها | ❌ | — | کار پیوسته: هر مرحله باید با نسخهٔ اصلی تلگرام مقایسه شود و باگ‌ها در `reports/DEFECTS.md` ثبت/رفع شوند |

## شمارش

- ✅ در بیلد: ۱۰، ۱۱، ۱۲، ۱۴، ۱۵ (۵ مورد)
- 🟡 ناقص یا تأیید بصری مانده: ۱، ۲، ۳، ۴، ۵، ۶، ۷، ۸، ۱۳، ۱۶، ۱۷، ۱۸ (۱۲ مورد)
- ❌ شروع نشده: ۱۹، ۲۰ (۲ مورد)
- ⛔ شدنی نیست: ۹ (۱ مورد)

## قاعدهٔ نگهداری

1. قبل از هر مرحله: `reports/PROGRESS.md` → `reports/BACKLOG.md` → همین فایل.
2. هر مرحله در همان کامیت: گزارش `reports/stage-NN-*.md` + این جدول + `PROGRESS.md` + `BACKLOG.md`.
3. هیچ ✅ بدون پچ اعمال‌شده و گزارش؛ هیچ تغییری در `patch_files/` بدون گزارش مرحله.
