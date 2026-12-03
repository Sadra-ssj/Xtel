# stage-31 — صفحهٔ اصلی چت‌ها، بخش ۱: نوار بالا، نوار فولدرها، ترتیب چت‌ها

- تاریخ: 2026-12-03
- کامیت: (همین کامیت)
- کامیت مبنا: `92c8a52` (پس از ریباس روی `34b6848`)

## وضعیت بیلد قبلی (stage 30)

بیلد `#45` (ران `47172340013` روی `92c8a52`) **success** شد و ریلیز **`xtel-45`** با هر
چهار asset منتشر شد: `Xtel-arm64-v8a.apk` (۴۵٬۴۹۶٬۴۲۳ بایت)، `Xtel-armeabi-v7a.apk`
(۴۵٬۰۲۹٬۴۸۷ بایت)، `Xtel-patch.zip` (۲۸۱٬۲۹۵ بایت) و `xtel-release.yml` (۱۵٬۹۵۲ بایت).
لینک‌های دائمی:

- https://github.com/Sadra-ssj/Xtel/releases/download/xtel-45/Xtel-arm64-v8a.apk
- https://github.com/Sadra-ssj/Xtel/releases/download/xtel-45/Xtel-armeabi-v7a.apk
- https://github.com/Sadra-ssj/Xtel/releases/download/xtel-45/Xtel-patch.zip
- https://github.com/Sadra-ssj/Xtel/releases/download/xtel-45/xtel-release.yml

پس از آن، ران `47216445552` روی کامیت خودکار `80bb8fc` **cancelled** شد (این ران خودِ
کامیت CI را دوباره بیلد می‌کرد، نه کد تازه)؛ پس آن را نادیده می‌گیریم.

## چه چیزی در این مرحله ساخته شد

این مرحله سه بخش از مشخصات «مرحله ۱: صفحهٔ اصلی چت‌ها» را می‌سازد و بخش لیست/گرید را
به صف می‌گذارد (بخش ۲ در `BACKLOG.md`).

### مورد ۱۰ — نوار بالا

- عددها یک‌جا در `XtelChatsScreen` هستند: ارتفاع نوار ۵۶dp، آیکون‌ها ۲۴dp با مرکز ۲۸dp،
  نام از ۱۶dp بعد از ناحیهٔ لمسی سه‌خط و ۲۰sp، گلیف روح ۲۰dp، محو/کوچک‌شدن ۲۰۰ms.
- نام Xtel هرگز با متن وضعیت عوض نمی‌شود (از stage-12: گلیف چرخنده/سپر کنار نام).
- گلیف روح (`XtelGhostGlyph`، بدون فایل تصویر تازه، رنگ `0xffe91e78`) فقط وقتی Ghost Mode
  روشن است سمت چپ ذره‌بین دیده می‌شود؛ لمسش حالت را خاموش می‌کند با fade+scale ۲۰۰ms.
- منوی سه‌نقطه دو ردیف تازه گرفت: **Proxy** و **Ghost Mode**، هر کدام با سوییچ داخل همان
  ردیف (`addXtelSwitchRow`)، بدون باز شدن صفحهٔ تازه. Ghost Mode همان یک مقدار مشترک است
  (نوار بالا، این منو، و Xtel Settings). Proxy از تنظیم خود تلگرام استفاده می‌کند
  (`SharedConfig.isProxyEnabled` / `ConnectionsManager.setProxySettings`)؛ اگر پروکسی‌ای ثبت
  نشده باشد، همان ردیف صفحهٔ پروکسی را باز می‌کند.

### مورد ۱۳ — نوار فولدرها

- ارتفاع نوار: `TABS_HEIGHT_DP` از ۳۶ به `FOLDER_STRIP_DP = 44` تغییر کرد.
- نام فولدر ۱۳sp شد (`FOLDER_NAME_SP`) و گلیف ۲۰dp با ۱۰dp پدینگ هر طرف و ۶dp فاصله
  (`FOLDER_ICON_DP`, `FOLDER_PADDING_DP`, `FOLDER_ICON_GAP_DP`).
- فولدر فقط-آیکون ۴۴dp عرض دارد (`FOLDER_ICON_ONLY_DP`)، پس هشت فولدر در یک گوشی ۶ اینچی
  بدون اسکرول جا می‌شود.
- نشانگر انتخاب: خط ۳dp گوشه‌گرد صورتی زیر فولدر انتخاب‌شده
  (`FOLDER_SELECTION_DP`، در `FilterTabsView.drawSelector`)، هم‌حرکت با انیمیشن خود تلگرام.
- در حالت فقط-آیکون، نام فولدر باز **کنار** نام برنامه در نوار بالا نوشته می‌شود (نه جای آن):
  فاصله ۸dp، ۱۱sp، رنگ متن ثانویه، هم‌خط با پایهٔ نام برنامه، و با انیمیشن عنوان خود
  `ActionBar` محو/عوض می‌شود (`XtelChatsScreen.titleWithFolder`). نام Xtel همیشه سرجایش است.
- فولدر علاقه‌مندی‌ها از stage-20 یک فولدر مستقل واقعی است، نه فهرست سنجاق‌شده‌ها.

### مورد ۳ — ترتیب چت‌ها

- حالت پیش‌فرض هر فولدر «پربازدید و آخرین بازدید» است: سنجاق‌شده‌ها بالا، بعد آخرین چتی که
  کاربر باز کرده، بعد به ترتیب تعداد باز شدن‌ها (در تساوی، آن که دیرتر باز شده بالاتر)، و
  چت‌های هرگز بازنشده پایین.
- رسیدن پیام تازه **هیچ** ترتیبی را عوض نمی‌کند: شمارش فقط وقتی بالا می‌رود که کاربر چت را
  از صفحهٔ چت‌ها باز کند (`recordVisit` در `onItemClick`، بیرون از حالت انتخاب).
- شمارش per-account در تنظیمات اصلی حساب ذخیره می‌شود (`xtel_chat_visits`) و با حذف کامل چت
  پاک می‌شود (`forgetVisit` در `MessagesController.deleteDialog`).
- حالت دوم «تازه‌ترین پیام» (همان ترتیب خود تلگرام) از منوی سه‌نقطهٔ صفحهٔ اصلی و از Xtel
  Settings برای هر فولدر جدا انتخاب می‌شود (`XtelChatsScreen.orderModeFor` / `rememberOrderMode`).

### یکسان‌سازی (قاعدهٔ ۲)

پیاده‌سازی قبلی sort در `XtelChatFolders` (کلید `xtel_folder_sort`، `SORT_NEWEST` /
`SORT_MORE_AND_LAST_SEEN`، `sortDialogs`، `unreadOf`) **حذف** شد؛ حالا تنها یک پیاده‌سازی
(`XtelChatsScreen`) وجود دارد و فراخوانی در `MessagesController.sortDialogs` به آن وصل است.
برچسب‌های قبلی `XtelSortMoreAndLastSeen`/`XtelSortNewest` دیگر استفاده نمی‌شوند.

## بررسی انجام‌شده

- اعمال پچ روی کلون تازهٔ `DrKLO/Telegram` (`ac44f6f`): **`ALL PATCHES APPLIED`** (۳۴ بند).
- `javalang` روی `XtelChatsScreen.java`، `XtelChatFolders.java`، `XtelGhostGlyph.java`،
  `DialogsActivity.java` و `FilterTabsView.java`: **parse ok**. `MessagesController.java` در
  `javalang` خطا می‌دهد؛ **همین файл دست‌نخورده هم خطا می‌دهد** (محدودیت پارسر، نه پچ ما).
- `grep`: هیچ `XtelChatFolders.SORT_` / `sortModeFor` / `rememberSortMode` باقی نمانده.
- `grep`: `XtelChatsScreen.order` در `MessagesController:20611`، `recordVisit` در
  `DialogsActivity:8178`، `forgetVisit` در `MessagesController:8062`، دو ردیف سوییچ و ۱۹ ارجاع
  به `xtelGhostButton`.
- `XtelGhostPreview` هیچ `readHistory`/`readMessages`/`markMessagesAsRead` ندارد (قانون پیش‌نمایش).
- `strings.xml` با XML پارس شد؛ کلیدهای `key_actionBarDefaultSubmenuItem`،
  `key_actionBarDefaultSelector` و `key_actionBarDefaultSubtitle` در `Theme.java` موجودند.
- زیپ: `make_zip.py` → ۵۵ ورودی و `--check` = **up to date**.
- کامپایل اندروید در این محیط ممکن نیست (SDK/NDK نیست)؛ پس فقط پچ + پارس + grep.

## ماندهٔ این مرحله (بخش ۲، در `BACKLOG.md` ردیف ۱)

- مورد ۱۷ (لیست): بدون پیام آخر، نام وسط ردیف، ساعت بالا/بج پایین، آیکون چشم ۲۰dp و
  bottom sheet ۵ پیامی.
- مورد ۴/۱۷ (گرید): ۴ ستون (۵ در عریض/تبلت)، ۱۴dp گوشه، ۸dp حاشیه، نام ۱۲sp، بج
  حداقل ۱۸dp، آیکون پیش‌نمایش ۲۲dp، پدینگ بالای گرید = ۵۶+۴۴، fade+scale ۱۸۰ms و
  cross-fade ۲۰۰ms.
- `XtelGhostPreview` باید محدودیت ۵ (لیست) / ۲۰ (گرید) بگیرد.
- تأیید بصری همهٔ بخش‌های بالا روی APK.

## منابع

- `docs/Xtel_new_patch_20_items.txt` (متن خوانای ۲۰ مورد، منبع حقیقت).
- `.github/workflows/xtel-release.yml` (مارکر به stage 31 رفت).
- `Xtel-patch.zip` (همگام، ۵۵ ورودی).
