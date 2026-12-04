# stage-33 — رفع شکست کامپایل ران `47237371210` (نمادهای `XtelChatFolders` / `XtelChatsScreen`)

تاریخ: ۲۰۲۶-۱۲-۰۴ · کامیت: کامیت جاری · شاخه: `main`

## شکست

ران `47237371210` روی کامیت `a5a02e9` (stage-32) **failure** شد. گام NDK این بار درست بود
(در لاگ `ci/gradle-arm64-v8a.tail.log` دیگر هیچ خطای `Install NDK` / `Archive is not a ZIP`
نیست)، ولی هر دو job (`144719792467` arm64-v8a، `144719792924` armeabi-v7a) در
`:TMessagesProj:compileReleaseJavaWithJavac` با **۲۴ خطای «cannot find symbol»** شکستند:

```
DialogsActivity.java:3753/3822/3823/3826: error: cannot find symbol
  symbol: variable XtelChatsScreen
DialogsActivity.java:3849-3855: error: cannot find symbol
  symbol: method iconTabs(int) / layoutMode(int,int) / setLayoutMode(int,int,int)
  symbol: variable LAYOUT_GRID / LAYOUT_LIST   location: class XtelChatFolders
DialogsActivity.java:4408: error: cannot find symbol
  symbol: method ghostMode(int)               location: class XtelChatFolders
XtelChatsScreen.java:138/143: error: cannot find symbol
  symbol: method ghostMode(int) / setGhostMode(int,boolean)  location: class XtelChatFolders
XtelSettingsActivity.java:85/147: error: cannot find symbol
  symbol: method ghostMode(int)               location: class XtelChatFolders
```

## علت ریشه‌ای (دو تا، هر دو از stage-31)

1. **`XtelChatsScreen` بدون import.** پچ stage-31 در `DialogsActivity` متن تازه‌ای با
   `XtelChatsScreen.orderModeFor(...)` نوشت، ولی `DialogsActivity` در پکیج
   `org.telegram.ui` است و `XtelChatsScreen` در `org.telegram.messenger`؛ بقیهٔ ارجاع‌ها
   کامل (`org.telegram.messenger.XtelChatsScreen`) بودند و فقط این چهار خط کوتاه نوشته
   شده بودند، پس `javac` کلاس را پیدا نمی‌کرد.
2. **API جاافتادهٔ `XtelChatFolders`.** stage-31 برای انتقال «مرتب‌سازی» به
   `XtelChatsScreen` کل فایل `XtelChatFolders.java` را با نسخهٔ تازه جایگزین کرد و در این
   بازنویسی `iconTabs`/`setIconTabs`، `layoutMode`/`setLayoutMode` و `LAYOUT_LIST`/
   `LAYOUT_GRID` و همچنین `ghostMode`/`setGhostMode` از فایل حذف شدند، در حالی که
   `DialogsActivity` (منوی تب‌های آیکونی، گرید فولدر، badge روح)، `XtelSettingsActivity`
   و خود `XtelChatsScreen.ghostOn/setGhostOn` هنوز از آن‌ها استفاده می‌کنند. فقط
   «ترتیب/مرتب‌سازی» باید جابه‌جا می‌شد؛ «آیکون تب‌ها/گرید/Ghost» به `XtelChatFolders`
   تعلق دارند و نباید حذف می‌شدند.

## تغییر

- `patch_files/files/XtelChatFolders.java`: بازگرداندن API حذف‌شده، در یک جا و بدون نسخهٔ
  موازی:
  - `iconTabs(int)` / `setIconTabs(int, boolean)` با `KEY_ICON_TABS` (پیش‌فرض روشن)؛
  - `LAYOUT_LIST` / `LAYOUT_GRID`، `layoutMode(int,int)` / `setLayoutMode(int,int,int)`
    با `KEY_LAYOUT` و کش `layoutCache` (خطوط `id:mode:version`)؛
  - `ghostMode(int)` / `setGhostMode(int, boolean)` با `KEY_GHOST`؛
  - مرتب‌سازی (`SORT_*`، `sortModeFor`، `rememberSortMode`، `sortDialogs`) همچنان فقط در
    `XtelChatsScreen` است — یک پیاده‌سازی، مطابق تصمیم stage-31.
- `patch_files/apply_patches.py`: در بند importهای `DialogsActivity`،
  `import org.telegram.messenger.XtelChatsScreen;` هم اضافه می‌شود (کنار
  `XtelChatFolders`)؛ و شرط badge روح در `setOnItemClickListener` از
  `XtelChatFolders.ghostMode` به `XtelChatsScreen.ghostOn` تغییر کرد (همان تنظیم
  `KEY_GHOST`، از مسیر تازه‌ای که بقیهٔ کد اپ استفاده می‌کند).

## بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tgF patch_files/files` → `ALL PATCHES APPLIED`.
- مقایسهٔ خودکار «هر `Xtel<Class>.member` استفاده‌شده در کل سورس» با «اعضای `public static`
  تعریف‌شده»: `XtelChatFolders` → none، `XtelFolderIcons`/`XtelFullWidth`/`XtelGhostPreview`/
  `XtelStatusDrawable` → none؛ تنها موارد باقی‌مانده `ToggleHandler` و `Source` (اینترفیس‌های
  تودرتو، درست‌اند) و `XtelSideMenu.this` (مرجع نمونه).
- `import org.telegram.messenger.XtelChatsScreen;` در `DialogsActivity` تأیید شد (خط ۱۳۶).
- `python3 patch_files/make_zip.py` و `make_zip.py --check` (گزارش پایین).

## باقی‌مانده

- کامپایل اندروید در این محیط ممکن نیست؛ صحت این رفع با همین بررسی نمادها + `ALL PATCHES
  APPLIED` + زیپ همگام سنجیده شده و نتیجهٔ واقعی، ران بعدی ورک‌فلو است.
- پس از سبزی ران: ریلیز `xtel-NN` با ۴ asset و بعد بخش ۲ صفحهٔ اصلی (موارد ۴/۱۷).

## اجرای ران تازه

مارکر خط ۲ ورک‌فلو به `stage 33` bump شد تا ران تازه شروع شود (ورک‌فلو فقط با تغییر
خودش اجرا می‌شود)؛ ران تازه `47246722308` روی `eea2f2a` شروع شد (in_progress، هر دو job،
حدود ۹۰ دقیقه). پس از سبزی: ریلیز `xtel-NN` با ۴ asset.
