# Xtel — لیست کار باقی‌مانده

هر آیتم از `CHECKLIST.md` می‌آید و به همان شماره ارجاع می‌دهد. ترتیب = ترتیب پیشنهادی اجرا (سریع و کم‌ریسک اول).
وضعیت هر آیتم را بعد از انجام، هم اینجا و هم در `CHECKLIST.md` عوض کن.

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

## B5 — مورد ۹: پیام‌های تمام‌عرض
- **کاری که باید بشود:** عرض حباب تا لبه‌های صفحه، همهٔ انواع پیام هم‌عرض، و کنترل‌ها (زمان/تیک/فلش فوروارد/دکمه‌های شناور) سر جای درست روی همان حباب.
- **محل:** `ChatMessageCell` (`setMessageObject`, اندازه‌گیری عرض)، `ChatActivity` برای مارجین‌ها، `ChatMessageCell.drawTime`.
- **ریسک:** بالا — پرکاربردترین کلاس چت است؛ بهتر است با یک سوییچ در Xtel Settings روشن/خاموش شود تا اگر جایی به‌هم ریخت، تلگرام اصلی هم در دسترس باشد.

## B6 — مورد ۸: کنسل واقعی دانلود ویدئو در پخش
- **اول بررسی، بعد کد:** سناریو را روی گوشی بازتولید کن (ویدئوی در حال Streaming، دکمهٔ کنسل، آیا `FileLoadOperation` واقعاً `cancel` می‌شود یا دوباره صف می‌شود).
- **محل احتمالی:** `MediaController` (گوش دادن به `FileLoader`), `FileLoadOperation.cancel()` و `FileLoader.cancelLoadFile`, `VideoPlayer`.
- **ریسک:** متوسط؛ بدون بازتولید، تغییر کورکورانه ریسک دارد.

## B7 — مورد ۳: باگ پاک‌شدن آیکون بعد از تغییر آیکون ✅ جزئی (stage-09)
- alias پیش‌فرض در Manifest صریح شد (icon/roundIcon/label). ردیف‌های Change Icon در این فورک وجود ندارد؛ نیاز به تست روی گوشی.
- **کاری که باید بشود:** در `AndroidManifest.xml`، `activity-alias`های تغییر آیکون تلگرام (هر alias با `mipmap` و `label` خودش) بررسی شوند؛ اگر آیکون پکیج `com.xtel.app` را ندارند یا به منبع حذف‌شده اشاره می‌کنند، درست شوند. اگر اصلاح مطمئن نبود، ردیف‌های «Change Icon» در تنظیمات حذف/غیرفعال شوند تا کاربر هرگز آیکون خالی نگیرد (آیکون مورد ۱ از قبل ثابت است).
- **ریسک:** متوسط؛ manifest حساس است.

## B8 — مورد ۴: Chat Folders، Sort و پرش لیست
- **کاری که باید بشود:**
  1. ست فولدرهای آماده (User، Group، Sgroup، Channel، Bot، Favorite، Owner) — ساخت خودکار هنگام اولین اجرا با `TL_messages_updateDialogFilter` یا پیشنهاد آماده در صفحهٔ Add Folder (`FiltersSetupActivity` / `FilterCreateActivity`).
  2. گزینهٔ Sort «More & Last Seen» در هر فولدر + ذخیرهٔ انتخاب (نیاز به فیلد جدید روی `DialogFilter` یا SharedPreferences).
  3. رفع پرش: علت را با `DialogsActivity`/`DialogsAdapter` و ترتیب `messagesController.getDialogs` پیدا کن؛ مرتب‌سازی باید پایدار باشد تا با هر پیام تازه، بلوک گروه/کانال جابه‌جا نشود.
- **ریسک:** بالا — فولدرها به سرور sync می‌شوند؛ قبل از تغییر، رفتار `DialogFilter` و `MessagesController.dialogFilters` در `21f7d10` خوانده شود.

## B9 — مورد ۵: List/Grid و Ghost Mode
- **Grid:** آداپتر دوم برای `DialogsActivity` (پروفایل مربعی، نام زیر تصویر، شمارندهٔ نخوانده) + سوییچ در هر فولدر.
- **Ghost Mode:** پیش‌نمایش ۲۰ پیام بدون Seen و بدون تیک دوم تا وقتی چت کامل باز شود (`ChatActivity` + `MessagesController` مسیر `markDialogAsRead`).
- **ریسک:** بالا و بزرگ‌ترین آیتم لیست (آداپتر جدید = لایه‌بندی، اسکرول، حافظه). باید جدا و با احتیاط انجام شود.

## B10 — مورد ۶: گزینه‌های منوی پیام از Plus
- **کاری که باید بشود:** فهرست منوی Plus را کنار منوی فعلی بگذار و فقط موارد **غیرتکراری و کاربردی** را اضافه کن (شرط PDF و مورد ۱۰). کاندیدهای امن: «Copy Link»، «Save to Saved Messages»، «Forward as Copy»، «Show message time in detail»، «Select text».
- **محل:** `ChatActivity.showMessageMenu` / `MessageMenu` و ردیف‌های `MessageMenuItem`.
- **ریسک:** کم تا متوسط؛ فقط باید با موارد موجود تلگرام تکراری نشود.

## B11 — مورد ۱۰: بازبینی نهایی مینیمال
- پایان هر مرحله: چک شود هیچ گزینهٔ اصلی حذف نشده، افکت‌ها کوتاه‌اند، و چیزی با تلگرام تکراری نیست.

## خارج از محدودهٔ اپ
- **مورد ۱۱ (Play Protect):** از داخل اپ شدنی نیست؛ بسته است.
