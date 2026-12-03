# Xtel — لیست کار باقی‌مانده

هر آیتم از `CHECKLIST.md` می‌آید و به همان شماره ارجاع می‌دهد. ترتیب = ترتیب پیشنهادی اجرا (سریع و کم‌ریسک اول).
وضعیت هر آیتم را بعد از انجام، هم اینجا و هم در `CHECKLIST.md` عوض کن.

## ⚠️ صف کار قفل‌شده (2026-11-29)

این ترتیب تا وقتی همهٔ موارد انجام نشده عوض نمی‌شود. هر درخواست تازهٔ کاربر به‌عنوان **مورد ۱۹ به بعد**
در `CHECKLIST.md` ثبت می‌شود و **هیچ‌وقت** جای موارد ۱–۱۸ را نمی‌گیرد و اولویتش را عوض نمی‌کند؛
فقط بعد از تمام‌شدن صف فعلی یا با اجازهٔ صریح کاربر، وارد نوبت می‌شود.

| نوبت | آیتم | مورد PDF | دلیل این جایگاه |
|------|------|-----------|------------------|
| ۱ | ~~**B5**~~ ✅ | ۹ — پیام‌های تمام‌عرض | **انجام شد (stage-18)؛** فقط تأیید بصری مانده |
| ۲ | ~~**B8**~~ ✅ (تأیید بصری مانده) | ۴ و ۲۲ — فولدرها + Sort + پرش لیست | بخش ۱ در stage-20 (هفت فولدر آماده) و بخش ۲ در stage-21 (Sort هر فولدر، لنگر لیست، منوی فولدر، تب‌های آیکونی) انجام شد |
| ۳ | ~~**B9**~~ ✅ (تأیید بصری مانده) | ۵ — List/Grid + Ghost Mode | در stage-23 انجام شد: `XtelGridView` (پروفایل مربعی + بج)، کلید Layout در منوی فولدر، شیت `XtelGhostPreview` (۲۰ پیام بدون Seen) با سوییچ؛ رفع نام فولدر در نوار بالا. بیلد اول قرمز شد (ایمپورت `ConnectionsManager`) و در stage-24 رفع شد |
| ۴ | ~~**B10**~~ ✅ (تأیید بصری مانده) | ۶ — منوی پیام Plus | در stage-26 انجام شد: «Message details» برای هر پیام کانال (Views/Forwards/Comments) بدون نیاز به ادمین. «Forward without quoting»/«Edit before forwarding» به‌عنوان کار بعدی با تصویر مرجع Plus ماند |
| ۵ | **B6** | ۸ — کنسل دانلود ویدئو | بدون بازتولید روی گوشی، تغییر کورکورانه ریسک دارد |
| ۶ | **B12** | ۲۳ — آیکون طلایی/برنزی/بنفش | کد و بیلد هر دو ABI موفق؛ پس از B6 فقط تست تغییر آیکون روی گوشی باقی است |
| ۷ | **B13** | ۲۴ — منوی Share/Copy/Direct Share روی آواتار | کد و بیلد هر دو ABI موفق؛ پس از B6 فقط تست تعاملات روی گوشی باقی است |
| — | B2b/B11 | ۱۰ — بازبینی مینیمال | پیوسته در هر مرحله |

موارد باز و کوچک که در جریان مراحل بالا بسته می‌شوند:
- ~~سمت منوی کناری~~ ✅ در stage-12 بسته شد: کادر و دکمهٔ سه‌خط هر دو چپ‌اند + هدر پروفایل (D5/D7).
- B7 (مورد ۳): نیاز به تست آیکون روی گوشی واقعی؛ بدون تست بسته نمی‌شود.
- B1/B2 و بقیهٔ ✅ها اگر با تغییرات تازه به‌هم ریختند، همان‌جا در گزارش مرحله ثبت شود.

## 📥 گزارش PDF ۲ (۲۰۲۶-۱۱-۳۰) — ثبت شد

`Xtel_Report_Issues.pdf` رسید و در [stage-17](stage-17-splash-and-zip-sync.md) پردازش شد:

| مورد | متن گزارش | جای رسیدگی |
|------|-----------|------------|
| ۲۰ | آبی‌های باقی‌مانده در نصب/ورود/پاپ‌آپ مجوز | **انجام شد (ریشه D8):** `Xtel-patch.zip` کهنه بود و پچ R2 را نداشت → زیپ بازسازی شد + `make_zip.py --check` |
| ۲۱ | اسپلش با لوگوی رسمی تلگرام | **انجام شد:** `xtel_splash_320.xml` روی هر دو استایل اسپلش |
| ۲۲ | ساخت فولدرهای User/Group/S'group/Channel/Bot/Favorite/Owner | مرحلهٔ ۱ **B8** (همان آیتم، جدا انجام نمی‌شود) |
| ۲۳ | آیکون طلایی/برنزی/بنفش | نوبت تازهٔ **B12** |
| ۲۴ | منوی Share/Copy/Direct Share روی آواتار | نوبت تازهٔ **B13** |

- **صف قفل‌شده دست نمی‌خورد:** B5 → B8 → B9 → B10 ✅ → B6، بعد B12 → B13.
- ایرادهای روی کارهای قبلی (D1/D2/D5/D7) در `reports/DEFECTS.md` به‌روز شدند؛ ریشه‌شان یک چیز بود: زیپ کهنه.

## 🔧 قاعدهٔ تازهٔ بیلد (از stage-17)

1. هر تغییر در `patch_files/` باید در همان مرحله با `python3 patch_files/make_zip.py` در زیپ هم بنشیند.
2. قبل از کامیت: `python3 patch_files/make_zip.py --check` باید `up to date` بدهد؛ اگر `STALE` داد، زیپ بازسازی می‌شود.
3. زیپ کهنه = بیلدی که کد کهنه دارد، بدون هیچ خطای CI — دقیقاً همان چیزی که گزارش آبی‌ها را ساخت.

## ✅ مورد ۱۹ (۲۰۲۶-۱۱-۳۰) — سبزکردن بیلد و گرفتن APK — بسته شد

روی `76c531d` ران [`46407008695`](https://github.com/Sadra-ssj/Xtel/actions/runs/46407008695) با نتیجهٔ **success** تمام شد.
علت توقف قبلی: مخزن خصوصی + تمام‌شدن سهمیهٔ دقیقه‌های Actions؛ با public شدن مخزن رفع شد.

1. ✅ کامپایل جاوا: `:TMessagesProj:compileReleaseJavaWithJavac` → BUILD SUCCESSFUL ([stage-15](stage-15-local-compile-verification.md)).
2. ✅ لینک منابع اپ: `:TMessagesProj_App:processAfatReleaseResources` → BUILD SUCCESSFUL.
3. ✅ خواندن `ci/status-*.txt`: هر دو ABI `job_status=success`، و `ci/status-publish.txt` → `publish_status=success`.
4. ✅ آرتیفکت APK: چهار آرتیفکت؛ ریلیز `xtel-18` با `Xtel-arm64-v8a.apk` (۴۲٬۴۸۸٬۲۹۸ بایت)
   و `Xtel-armeabi-v7a.apk` (۴۱٬۲۱۰٬۳۵۴ بایت)، هر دو با `.idsig` (امضاشده).
5. ✅ تأیید کاربر: نصب روی گوشی و ورود بدون مشکل.

باقی‌ماندهٔ این مورد فقط **بصری** است: رنگ نقطه‌های وضعیت/سپر، صورتی‌شدن کامل تم و دیالوگ‌ها،
جای دکمهٔ منو در چپ، هدر پروفایل در کشو، و نبود فضای خالی کادر سرچ — جزئیات در [stage-16](stage-16-ci-run-green.md).

## انجام‌شده در stage-12

- **R1 (D1) ✅ کامل** — کل ریاضی اسکرول به `getSearchFieldHeightDp()` وصل شد (بند ۲۷ پچ).
- **R2 (D2) ✅ پچ‌شده** — `Theme.xtelPinkifyBlueAccents` روی جدول رنگ نهایی روز/شب اجرا می‌شود (بند ۲۸).
- **D5/D7 ✅** — دکمهٔ منو چپ، گلیف وضعیت رنگی متحرک + سپر، هدر پروفایل در کشو.
- ترتیب صف قفل‌شده دست نخورد: B5 → B8 → B9 → B10 → B6.

## انجام‌شده در stage-08

- B1 (مورد ۱۲) ✅ — نام Xtel ثابت + گلیف وضعیت.
- B2 (مورد ۲) ✅ — QR پروکسی روی صفحهٔ خوش‌آمد.

## B3 — مورد ۱۷: صفحهٔ Xtel Settings + سمت منو ✅ (stage-09)
- `XtelSettingsActivity` ساخته شد (HeaderCell/TextCheckCell/TextInfoPrivacyCell) و در `SettingsActivity` (id 100) و منوی کناری وصل شد.
- سمت چپ/راست منو هنوز باز است.
- **کاری که باید بشود:** `XtelSettingsActivity` (BaseFragment + ScrollView + `HeaderCell`/`TextSettingsCell`/`TextCheckCell`/`TextInfoPrivacyCell`)، اتصال ردیف `Settings` در `XtelSideMenu` و افزودن ردیف «Xtel Settings» در `SettingsActivity`.
- **همچنین:** تصمیم نهایی دربارهٔ سمت چپ/راست منو (PDF چپ می‌خواهد؛ الان راست است چون با لوگو تداخل داشت) — یا تداخل حل شود و چپ برود، یا دلیل در گزارش ثبت شود.
- **ریسک:** متوسط (اکتیویتی جدید، ولی مستقل).

## B4 — مورد ۱۸: اکشن‌های کاربردی در نوار Select ✅ (stage-09)
- اکشن «Select All» (id 74) با وکتور `xtel_select_all.xml` در هر دو شاخهٔ `createActionMode` اضافه شد و در `onItemClick` پیاده شد.
- **کاری که باید بشود:** اکشن تازه در `ChatActivity.createActionMode()`؛ پیشنهاد اول: **Select All** (تکرار `addToSelectedMessages` روی همهٔ پیام‌ها) + آیکون وکتور `xtel_select_all.xml` و id جدید `xtel_select_all = 71`، برنچ `} else if (id == xtel_select_all)` پیش از برنچ `copy`.
- **بعدش (اختیاری):** «Copy as quote»، «Forward without author»، «Save to Saved Messages» اگر در PDF نمونه دیده شده بود.
- **ریسک:** متوسط (id جدید در `ChatActivity`؛ باید با `onItemClick` و `ActionMode` هم‌خوان باشد).

## B5 — مورد ۹: پیام‌های تمام‌عرض ✅ (stage-18، تعمیر stage-19)
- **انجام شد:** `XtelFullWidth` (کلید `xtel_full_width`، پیش‌فرض خاموش) + سوییچ واقعی در Xtel Settings +
  عرض یکسان برای متن/نقل‌قول/کپشن/لینک‌پرویو/فایل/عکس/ویدئو از طریق `getMaxMessageTextWidth()`،
  `getXtelFullWidthTarget()` و `applyXtelFullWidth()`.
- **تعمیر stage-19:** عرض حباب/متن/مدیا فقط از `XtelFullWidth` (`insetDp`/`bubbleWidth`/`backgroundWidth`/
  `textWidth`) می‌آید. متن قبلاً ۳۰dp پهن‌تر از حباب چیده می‌شد (بیرون‌زدگی متن و ریپلای) و عکس‌ها با
  `photoHeight = photoWidth*2 + dp(20)` کشیده می‌شدند؛ هر دو حذف شد. لنگر بند ۱۷ هم برای master ۱۳.۴.۰
  اصلاح شد تا پچ با تغییرهای upstream نشکند.
- **مستثنا با دلیل:** آلبوم (گرید چندسلولی)، ویدئوی گرد، استیکر و پیام‌های سیستمی/تاریخ.
- **مانده:** تأیید بصری کاربر روی APK تازه — [stage-18](stage-18-full-width-messages.md)،
  [stage-19](stage-19-unified-bubble-width.md).

## B6 — مورد ۸: کنسل واقعی دانلود ویدئو در پخش

- **رفتار UX تأییدشده (stage-39):** با زدن Cancel، ویدئو از داده‌هایی که تا همان لحظه دریافت و بافر شده‌اند پخش را ادامه می‌دهد؛ در انتهای همان بازه متوقف می‌شود. هیچ chunk تازه‌ای نباید درخواست شود و دانلود نباید خودکار از نو صف شود.
- **پچ اولیه اضافه شد (stage-39):** FileStreamLoadOperation هنگام لغو، طول پیوستهٔ دادهٔ دانلودشده از آفست فعلی را snapshot می‌کند؛ read معلق را بیدار می‌کند؛ readهای بعدی فقط تا مرز snapshot مجازند و سپس EOF می‌دهند. در stage-40 قفل مشترک بین مسیر read و cancel طراحی شد؛ stage-41 خطای escaping در رشته‌های exact-match patcher را اصلاح کرد تا پچ واقعاً روی سورس اعمال شود. قفل تضمین می‌کند پس از ثبت لغو، هیچ read هم‌زمانی نتواند loadStreamFile() را دوباره صف کند. ChatMessageCell قبل از FileLoader.cancelLoadFile()، stream فعال همان سند را علامت‌گذاری می‌کند.
- **رفع close/read race:** شرط حلقه از (availableLength == 0 && opened) || file == null به opened && (availableLength == 0 || file == null) تغییر می‌کند؛ پس file == null به‌تنهایی نمی‌تواند بعد از بسته‌شدن stream حلقهٔ read را زنده نگه دارد.
- **ماندهٔ اجباری:** اجرای پچ روی کلون تازه، اعتبارسنجی Java و XML، بیلد Release هر دو ABI، سپس تست دستگاهی: پخش بافر قبلی ادامه یابد، هیچ درخواست شبکهٔ تازه‌ای ثبت نشود، در مرز بافر EOF رخ دهد، و بازکردن مجدد/دانلود دستی بعدی کار کند. تا پایان این موارد B6 بسته نمی‌شود.
- **ریسک باقی‌مانده:** هم‌زمانی read در حال اجرا با snapshot لغو و رفتار فایل موقت روی دستگاه واقعی باید تست شود؛ بیلد سبز به‌تنهایی تأیید عملکرد نیست.
## B7 — مورد ۳: باگ پاک‌شدن آیکون بعد از تغییر آیکون ✅ جزئی (stage-09)
- alias پیش‌فرض در Manifest صریح شد (icon/roundIcon/label). ردیف‌های Change Icon در این فورک وجود ندارد؛ نیاز به تست روی گوشی.
- **کاری که باید بشود:** در `AndroidManifest.xml`، `activity-alias`های تغییر آیکون تلگرام (هر alias با `mipmap` و `label` خودش) بررسی شوند؛ اگر آیکون پکیج `com.xtel.app` را ندارند یا به منبع حذف‌شده اشاره می‌کنند، درست شوند. اگر اصلاح مطمئن نبود، ردیف‌های «Change Icon» در تنظیمات حذف/غیرفعال شوند تا کاربر هرگز آیکون خالی نگیرد (آیکون مورد ۱ از قبل ثابت است).
- **ریسک:** متوسط؛ manifest حساس است.

## B12 — مورد ۲۳: آیکون‌های طلایی، برنزی و بنفش (تازه، stage-17)

- **پیاده‌سازی و بیلد (stage-29/31/35):** سه عضو عادی Gold/Bronze/Purple به `LauncherIconController`، رشته‌ها، aliasهای Manifest و منابع adaptive/legacy اضافه شدند؛ foreground اصلی Xtel حفظ شده است. پچ روی سورس تازه اعمال شد و هر دو ABI در بیلد Release امضاشده کامپایل شدند.
- **مانده:** تغییر هر سه آیکون و بازگشت به Default روی گوشی واقعی تست شود. تا آن زمان مورد ۲۳ جزئی است، نه کامل.
- **درخواست:** در `Chat Settings → App Icon` علاوه بر Default/Vintage/Aqua، سه آیکون طلایی، برنزی و بنفش هم باشد (گزارش PDF ۲، بند ۴).
- **محل:** `LauncherIconController.LauncherIcon` (شش عضو فعلی)، `AndroidManifest.xml` (سه `activity-alias` تازه)، `strings.xml` (`AppIconGold`/`AppIconBronze`/`AppIconPurple`)، و سه دراوابل پس‌زمینهٔ گرادیان + سه `mipmap-anydpi-v26` تازه.
- **نکته:** foreground همان آیکون Xtel (مورد ۱) می‌ماند؛ فقط پس‌زمینه عوض می‌شود، تا سه رنگ با هویت اپ یکی باشند.
- **ریسک:** کم تا متوسط؛ فقط منابع و یک enum، ولی manifest حساس است (کنار B7).

## B13 — مورد ۲۴: منوی Share / Copy / Direct Share روی آواتار (تازه، stage-17)

- **پیاده‌سازی اولیه (stage-30):** تپ روی خود آواتار از `DialogCell` به `DialogsActivity` می‌رود؛ سه گزینه Share/Copy/Direct Share اضافه شد. long-press تلگرام دست‌نخورده است.
- **مانده:** تأیید CI و تست واقعی روی گوشی برای row tap، story tap، selection mode و resolver/direct-share.
- **درخواست:** کلیک روی آواتار در لیست چت‌ها، یک منوی سه‌گزینه‌ای باز کند: Share، Copy، Direct Share — برای شخص، گروه، کانال و ربات (گزارش PDF ۲، بند ۵).
- **محل:** `DialogCell` (کلیک روی `imageView`) → پاپ‌آپ سبک در `DialogsActivity`؛ Share = `Intent.ACTION_SEND` با لینک `t.me/...` یا متن، Copy = `ClipboardManager`، Direct Share = `Intent.ACTION_SEND` + `createChooser` با `ClipData`.
- **محدودیت:** منوی long-press فعلی تلگرام دست نمی‌خورد (مورد ۱۰: بدون حذف قابلیت و بدون تکرار).
- **ریسک:** متوسط؛ `DialogCell` پرمصرف است، پس پاپ‌آپ باید سبک و بدون alloc در `bind` باشد.

## B8 — مورد ۴: Chat Folders، Sort و پرش لیست ✅ (stage-20 + stage-21، تأیید بصری مانده)

- **انجام شد (بخش ۱، stage-20):** هفت فولدر آماده در صفحهٔ Folders با یک تپ (`XtelChatFolders.suggestions` + سکشن تازه در `FiltersSetupActivity`)؛ چهار ست سروری خالص، سه ست (Supergroups/Favourites/Owner) با باریک‌کردن روی دستگاه در `DialogFilter.includesDialog`.
- **انجام شد (بخش ۲، stage-21):**
  - تب آیکونی نام کامل فولدر را روی `Tab.title` نگه می‌دارد (خواندهٔ TalkBack/contentDescription، حالت ویرایش) و
    در رسم فقط گلیف+شمارنده کشیده می‌شود؛ `setXtelFolderGlyph` گلیف و عرضِ ۱۹dp را با هم حساب می‌کند (stage-22).
  - Sort هر فولدر: «More & Last Seen» (نخوانده‌ها اول) در کنار «newest message»، از منوی فولدر و ذخیره در `mainPreferences` (`xtel_folder_sort`)؛ اعمال در `MessagesController.sortDialogs` با یک مرتب‌سازی پایدار.
  - پرش لیست: `reloadViewPageDialogs` ردیف بالای صفحه را پیش از آپدیت به خاطر می‌سپارد و با همان آفست برمی‌گرداند (`DialogsAdapter.xtelDialogIdAt` / `xtelIndexOfDialog`).
  - منوی فولدر: «Mute for…» (۱ ساعت / ۸ ساعت / ۲ روز) و کلید «Show only folder icons».
  - نوار تب‌ها آیکونی شد و نام فولدر باز در نوار بالا نوشته می‌شود (`xtel_folder_icon_tabs`، پیش‌فرض روشن).
- **مانده:** تأیید بصری روی APK تازه؛ بج نخواندهٔ فولدرهای باریک‌شده همان شمارندهٔ فیلتر سروری است.

## B8 (نسخهٔ اولیهٔ تحلیل — برای مرجع)
- **متن PDF (تأیید‌شده):** فولدرهای آمادهٔ لازم برای Add: User، Group، Sgroup (Super Group)، Channel، Bot، Favorite، Owner. حالت Sort در هر فولدر «More & Last Seen» نام دارد: اول تنظیم شود، و با تازه‌ترین پیام (که رفتار فعلی تلگرام است) هم به‌عنوان گزینهٔ قابل انتخاب بیاید. همچنین گروه‌ها/کانال‌ها با هر پیام مدام به بالا نپرند و صفحه گیج‌کننده نشود.
- **کاری که باید بشود:**
  1. ست فولدرهای آماده (User، Group، Sgroup، Channel، Bot، Favorite، Owner) — ساخت خودکار هنگام اولین اجرا با `TL_messages_updateDialogFilter` یا پیشنهاد آماده در صفحهٔ Add Folder (`FiltersSetupActivity` / `FilterCreateActivity`). **این همان مورد ۲۲ گزارش تازه است.**
  2. گزینهٔ Sort «More & Last Seen» در هر فولدر + ذخیرهٔ انتخاب (نیاز به فیلد جدید روی `DialogFilter` یا SharedPreferences).
  3. رفع پرش: علت را با `DialogsActivity`/`DialogsAdapter` و ترتیب `messagesController.getDialogs` پیدا کن؛ مرتب‌سازی باید پایدار باشد تا با هر پیام تازه، بلوک گروه/کانال جابه‌جا نشود.
- **ریسک:** بالا — فولدرها به سرور sync می‌شوند؛ قبل از تغییر، رفتار `DialogFilter` و `MessagesController.dialogFilters` در `21f7d10` خوانده شود.

## B9 — مورد ۵: List/Grid و Ghost Mode
- **متن PDF (تأیید‌شده):** دو مدل چیدمان برای هر فولدر: پیش‌فرض تلگرام = لیست؛ Grid = پروفایل مربعی، نام زیر تصویر و **نشانگر تعداد پیام نخوانده**. Ghost Mode: با زدن روی نماد پیام نخوانده، تا ۲۰ پیام پیش‌نمایش داده شود **بدون Seen و بدون فعال شدن دو تیک**؛ Seen فقط با باز کردن کامل چت فعال شود.
- **Grid:** آداپتر دوم برای `DialogsActivity` (پروفایل مربعی، نام زیر تصویر، شمارندهٔ نخوانده) + سوییچ در هر فولدر.
- **Ghost Mode:** پیش‌نمایش ۲۰ پیام بدون Seen و بدون تیک دوم تا وقتی چت کامل باز شود (`ChatActivity` + `MessagesController` مسیر `markDialogAsRead`).
- **ریسک:** بالا و بزرگ‌ترین آیتم لیست (آداپتر جدید = لایه‌بندی، اسکرول، حافظه). باید جدا و با احتیاط انجام شود.

## B10 — مورد ۶: گزینه‌های منوی پیام از Plus
- **متن PDF (تأیید‌شده):** گزینه‌های منوی پیامِ Plus Messenger اضافه شود، فقط مواردی که در تلگرام اصلی **مشترک نیستند**. فهرست دقیق در PDF فقط تصویر است، پس مرجع انتخاب باید همان اسکرین‌شات Plus باشد.
- **کاری که باید بشود:** فهرست منوی Plus را کنار منوی فعلی بگذار و فقط موارد **غیرتکراری و کاربردی** را اضافه کن (شرط PDF و مورد ۱۰). کاندیدهای امن: «Copy Link»، «Save to Saved Messages»، «Forward as Copy»، «Show message time in detail»، «Select text».
- **محل:** `ChatActivity.showMessageMenu` / `MessageMenu` و ردیف‌های `MessageMenuItem`.
- **ریسک:** کم تا متوسط؛ فقط باید با موارد موجود تلگرام تکراری نشود.

## B11 — مورد ۱۰: بازبینی نهایی مینیمال
- پایان هر مرحله: چک شود هیچ گزینهٔ اصلی حذف نشده، افکت‌ها کوتاه‌اند، و چیزی با تلگرام تکراری نیست.

## وضعیت تأیید متن PDF (2026-11-29)

متن کامل `Xtel_Requirements.pdf` این بار خوانده شد. جزئیات موارد B5، B6، B8، B9 و B10 بالا از خود PDF تأیید شد.
سه مورد در PDF فقط **تصویر** است و از متن درنمی‌آید: فهرست آیتم‌های منوی Plus (مورد ۶)، نمونهٔ منوی Select (مورد ۱۸) و تصاویر آیکون/فولدر نمونه.
اگر لازم شد، همان تصاویر از کاربر گرفته می‌شود.

## خارج از محدودهٔ اپ
- **مورد ۱۱ (Play Protect):** از داخل اپ شدنی نیست؛ بسته است.


---

## صف اجرایی مرجع جدید — PDF بیست‌موردی (2026-12-03)

این PDF جدیدتر، منبع حقیقت فاز جاری است و ترتیب آن **دقیقاً ۱ تا ۲۰** اجرا می‌شود. صف قدیمی زیر برای سابقه و کارهای پیشین حفظ شده، اما دیگر اجازه ندارد ترتیب این فاز را جابه‌جا کند. نگاشت کامل در `docs/Xtel_Requirements_2026-12-03.txt` است.

| نوبت | PDF | کار اجرایی | هم‌پوشانی با پیاده‌سازی قبلی | وضعیت |
|---:|---:|---|---|---|
| ۱ | ۱ | بازطراحی هندسهٔ plane در launcher/foreground و هماهنگ‌کردن Gold/Bronze/Purple با foreground اصلی Xtel | آیکون پایه و سه تم رنگی قبلاً وجود دارند؛ plane درشت‌تر/مرکزی‌تر و foreground سه تم باید واقعاً Xtel باشد | 🟡 |
| ۲ | ۲ | ممیزی splash/login و صورتی‌سازی همهٔ حالت‌ها و QR | QR parser مشترک و انیمیشن lifecycle اصلاح شد؛ تبدیل آبی‌های کم‌اشباع نیز پوشش داده شد؛ CI مانده | 🟡 |
| ۳ | ۳ | الگوریتم per-folder با آخرین بازدید در صدر، سپس visit count و last visit؛ newest-message گزینهٔ جایگزین | شمارندهٔ محلی محدود/پاک‌سازی‌شونده، ثبت روی transition واقعی چت و مرتب‌سازی پس از جمع‌آوری کامل فولدر اضافه شد؛ CI مانده | 🟡 |
| ۴ | ۴ | تکمیل List/Grid و Ghost preview تا ۲۰ پیام، بدون read receipt | Grid چهار/پنج‌ستونه و آیکون preview مستقل اضافه شد؛ درخواست شبکه/timeout لغو می‌شود؛ patch validation سبز و APK compile مانده | 🟡 |
| ۵ | ۵ | منوی پیام Plus: فقط اکشن‌های غایب در Telegram رسمی | Reply/Copy/Copy Link/Forward/Pin/Translate و text selection در upstream وجود دارند؛ فقط Forward without quoting با drop_author اضافه شد | 🟡 |
| ۶ | ۶ | صفحهٔ Xtel Settings به‌عنوان مرجع همهٔ گزینه‌های اختصاصی و ذخیره‌سازی امن | صفحه فعلی حداقلی است | 🟡 |
| ۷ | ۷ | بازبینی Full-width برای تمام انواع پیام، RTL/LTR، مدیا و اندازه‌گیری | patch فعلی و تست ۲۵/۲۵ موجود؛ regression و layout جدید بررسی شود | 🟡 |
| ۸ | ۸ | صیقل بصری/عملکردی کل اپ، بدون حذف یا تکرار گزینه‌های رسمی | وظیفهٔ پیوسته، خروجی در هر مرحله ثبت شود | 🟡 |
| ۹ | ۹ | ارزیابی امکان نصب بدون Play Protect | خارج از کنترل اپ؛ محدودیت مستند شود، هیچ bypass ناامن اضافه نشود | ⛔ |
| ۱۰ | ۱۰ | تثبیت Xtel title، جای منو/سرچ، indicator Ghost و toggleهای Proxy/Ghost در overflow | نشانگر Ghost فقط هنگام فعال‌بودن در action bar ظاهر می‌شود؛ toggleهای Proxy/Ghost در overflow؛ validation سبز، APK compile مانده | 🟡 |
| ۱۱ | ۱۱ | اصلاح search overlay و جلوگیری از پوشاندن hamburger/menu | حاشیهٔ ۵۶dp در دو طرف فیلد بازشده اعمال شد؛ patch validation سبز، بررسی بصری روی عرض‌های کوچک مانده | 🟡 |
| ۱۲ | ۱۲ | شیت پایین‌صفحهٔ Forward با فیلتر Chat Folder | شیت موجود؛ جست‌وجو و glyphهای واقعی Xtel آماده؛ کنترل‌های QUOTE/TEXT/EDIT و اتصال رفتار هنوز مانده | 🟡 |
| ۱۳ | ۱۳ | کوچک‌سازی tabها و نمایش نام فولدر فعال کنار Xtel در حالت icon-only | فاصلهٔ tab به ۸dp، glyph رزرو ۱۶dp، نام فولدر با RelativeSizeSpan(0.5f) کنار Xtel؛ Run 28 سبز، بررسی بصری مانده | 🟡 |
| ۱۴ | ۱۴ | پاک‌سازی قطعی local/server drafts پس از حذف کامل چت | cleanDraft محلی + saveDraft خالی روی سرور حتی وقتی cache محلی draft ندارد؛ Run 28 سبز، تست relogin/network مانده | 🟡 |
| ۱۵ | ۱۵ | تکمیل آیتم‌های کاربردی Side Menu و انیمیشن ورود/خروج | پنل از چپ باز می‌شود؛ Wallet شرطی، Chat Folders دقیق و چیدمان داخلی RTL/LTR اضافه شد؛ Run 36 سبز، بررسی بصری مانده | 🟡 |
| ۱۶ | ۱۶ | تکمیل اکشن‌بار Select با اکشن‌های غیرتکراری مرجع | Select All حفظ شد؛ Save to Saved Messages با ensurePaidMessagesMultiConfirmationTopicKeys و SendMessagesHelper native اجرا می‌شود؛ Forward without quoting با native drop_author؛ Run 32 patch apply سبز، Java compile مانده | 🟡 |
| ۱۷ | ۱۷ | اصلاح Grid top inset، ۴/۵ ستون، badge و preview | Grid top inset از padding واقعی DialogsRecyclerView همگام می‌شود؛ سقف Ghost Preview برابر ۲۰ پیام مطابق PDF-04 باقی است؛ Run 32 سبز، APK compile مانده | 🟡 |
| ۱۸ | ۱۸ | شناسایی و فعال‌سازی حالت Rich Text/Article از تصویر PDF | مسیر native: Attachment (+) → Rich Text (Article)، فقط در صورت richEditorAvailable؛ label اختصاصی Xtel اضافه شد؛ Run 32 سبز | 🟡 |
| ۱۹ | ۱۹ | بازطراحی منوی سه‌نقطهٔ Chat بر اساس فهرست تصویر صفحهٔ ۱۷ | Recent Actions/Add Members با permission، Add to Folder picker، Favorites با pin native، First Message؛ Unmute/Boost/Clear History حفظ؛ Run 33 سبز | 🟡 |
| ۲۰ | ۲۰ | ممیزی نهایی fork در برابر Telegram رسمی؛ حفظ تمام قابلیت‌ها و حذف duplicate/bugs | collision استریم بین اکانت‌ها با کلید account/document رفع شد؛ Run 36 سبز؛ ممیزی RTL/LTR و lifecycle ادامه دارد | 🟡 |

### قواعد اجرای این صف
1. شماره‌های PDF در این جدول ثابت‌اند؛ هیچ آیتمی حذف، ادغام یا جابه‌جا نمی‌شود.
2. هم‌پوشانی با آیتم‌های قدیمی به معنی انجام‌شدن خودکار نیست؛ معیار، متن و تصویر PDF جدید است.
3. هر آیتم فقط پس از patch در `patch_files/`، اعمال موفق روی کلون تازه، اعتبارسنجی خودکار و گزارش stage به وضعیت ✅ می‌رود.
4. مورد ۹ فقط با محدودیت پلتفرم بسته می‌شود؛ هیچ تلاش برای دور زدن کنترل امنیتی Android اضافه نمی‌شود.


### Build blocker carried forward
- Stage 46's stale icon enum anchor is no longer present in the current validated patch set (Run 37 green).
- Stage 47's Java syntax error is traced to the extra closing brace after the PDF-03 sort insertion in apply_patches.py. Stage 65 removes it. Do not mark PDF-03 complete until a release build compiles both ABIs.
