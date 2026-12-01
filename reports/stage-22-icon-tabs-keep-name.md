# stage-22 — تب‌های آیکونی نام فولدر را نگه می‌دارند (مورد ۴ / B8)

- تاریخ: 2026-12-01
- کامیت: همان کامیتی که این فایل در آن است (`git log -1`)
- موارد چک‌لیست: ۴ (Chat Folders، بخش دوم B8) و ۲۲
- مرحلهٔ قبل: [stage-21](stage-21-folder-sort-and-icon-tabs.md)

## درخواست کاربر (تأیید‌شده)

> «تب‌های آیکونی نباید نام فولدر را برای دسترس‌پذیری و حالت ویرایش از دست بدهند — فقط در رسم
> آیکون تنها دیده شود و نام فولدر باز در نوار بالا درست باشد.»

یعنی: دادهٔ تب باید **نام کامل فولدر** را داشته باشد (تا TalkBack و حالت ویرایش آن را بخوانند)،
ولی در رسم، تب فقط گلیف و شمارنده را بکشد؛ و نام فولدر باز در نوار بالا (`actionBar`) درست بماند.

## ریشهٔ ایراد

در stage-21 برای باریک‌شدن تب‌ها، به `addTab` رشتهٔ خالی داده می‌شد:

```java
filterTabsView.addTab(a, filter.localId, xtelIconTabs ? "" : filter.name, ...);
```

از این‌جا دو جا نام فولدر را از دست می‌داد:

1. `FilterTabsView.TabView.setTab` → `setContentDescription(tab.title)` → TalkBack برای هر تب
   رشتهٔ خالی می‌خواند (و در `onInitializeAccessibilityNodeInfo` هم `tab.title` خالی بود).
2. هر مصرف‌کنندهٔ `tab.title` در حالت ویرایش/مرتب‌سازی تب‌ها همین رشتهٔ خالی را می‌دید.

## پچ (بند ۳۴–۳۶ `apply_patches.py`)

### `FilterTabsView.java`

- فیلد تازه در `Tab`: `public boolean xtelIconOnly;` — یعنی «این تب در رسم فقط گلیف نشان می‌دهد».
- `Tab.getXtelTitleWidth()`: در حالت آیکونی `0`، وگرنه `titleWidth`. فقط *رسم* از این استفاده می‌کند؛
  `title` دست‌نخورده می‌ماند.
- `Tab.getWidth(boolean store)`: در حالت آیکونی `titleWidth = 0` (عرض تب جمع می‌شود)، ولی نام در `title` هست.
- `TabView.onMeasure` / دو محل رسم `tabWidth` و `textX` از `getXtelTitleWidth()` می‌آیند (نه `titleWidth`).
- ساخت `textLayout` عنوان: در حالت آیکونی `textLayout = null` و `currentText = null` می‌شود، پس در رسم چیزی
  جز گلیف و شمارنده کشیده نمی‌شود؛ با برگشت به حالت عادی، دوباره از `title` ساخته می‌شود.
- انیمیشن تغییر عنوان وقتی تب آیکونی است اجرا نمی‌شود (وگرنه عنوانِ انیمیشنی روی گلیف کشیده می‌شد).
- `setXtelFolderGlyph(position, glyphRes, iconOnly)`: گلیف و حالت آیکونی را با هم روی تب می‌گذارد و
  `allTabsWidth` را به اندازهٔ تفاوت عرض اصلاح می‌کند (قبلاً `iconRes` بعد از `addTab` گذاشته می‌شد و
  ۱۹dp گلیف در عرض کل حساب نمی‌شد).

### `DialogsActivity.java`

- `addTab` دوباره **نام کامل** را می‌گیرد (`LocaleController.getString(R.string.FilterAllChats)` برای تب پیش‌فرض
  و `filter.name` برای بقیهٔ فولدرها).
- گلیف و حالت آیکونی با `filterTabsView.setXtelFolderGlyph(...)` برای هر تب (هر دو شاخهٔ All chats و فولدر)
  گذاشته می‌شود.

## نتیجه

- TalkBack روی هر تب نام کامل فولدر را می‌خواند (`contentDescription` = نام کامل، حتی در تب آیکونی) و
  شمارندهٔ نخوانده هم مثل قبل ضمیمه می‌شود.
- حالت ویرایش/مرتب‌سازی تب‌ها هم نام فولدر را در دادهٔ تب دارد.
- در رسم، تب فقط گلیف (۱۴dp) و شمارنده را نشان می‌دهد؛ نوار تب‌ها یک ردیف می‌ماند.
- نوار بالا همان `updateXtelFolderTitle()` را دارد: در حالت آیکونی نام فولدر باز در جای عنوان Xtel نوشته می‌شود
  و روی «All chats» عنوان برند برمی‌گردد (منبع: `filter.name`).
- هیچ گزینهٔ تلگرام حذف/تکراری نشد و فقط کلاس‌های همان مسیر تب‌ها عوض شدند.

## بررسی‌ها

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازه → **ALL PATCHES APPLIED**.
- `javalang` روی `FilterTabsView.java` و `DialogsActivity.java` → **parse ok**.
- `python3 patch_files/make_zip.py` و `--check` → `51 entries`، `up to date`.
- داخل زیپ: `xtelIconTabs ? ""` → **۰** (رشتهٔ خالی از مسیر تب‌ها رفت).
- کامپایل کامل جاوا در این محیط ممکن نیست (SDK/NDK نیست)؛ نتیجهٔ بیلد از Actions خوانده می‌شود.

## باقی‌مانده

- تأیید بصری روی APK بیلد تازه (TalkBack روی تب‌ها، حالت مرتب‌سازی تب‌ها، نام فولدر باز در نوار بالا،
  و برگشت فوری با خاموش‌کردن کلید «Show only folder icons»).
