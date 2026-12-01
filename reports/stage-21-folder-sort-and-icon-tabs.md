# stage-21 — Sort هر فولدر، رفع پرش لیست، و نوار فولدر آیکونی

**تاریخ:** ۲۰۲۶-۱۲-۰۱
**کامیت:** همین کامیت (`stage-21`)
**موارد چک‌لیست:** ۴ (بخش ۲) و ۲۲ — همان B8

## هدف

بخش دوم B8 از صف قفل‌شده، به‌علاوهٔ دو خواستهٔ تصویری کاربر در همان پیام:

1. Sort هر فولدر با نام «More & Last Seen»، در کنار رفتار فعلی تلگرام (تازه‌ترین پیام) به‌عنوان گزینهٔ قابل انتخاب.
2. لیست با رسیدن پیام تازه زیر انگشت جابه‌جا نشود.
3. گزینه‌های منوی فولدر مثل تصویر Plus: «Sort by unread messages» و «Mute for…».
4. نماد `chat folder` در نوار تب‌ها به‌عنوان یک گزینه، و نوشتن نام فولدر در نوار بالای صفحه، تا ردیف فولدرها از نظر عرض کوتاه بماند و جابه‌جایی سریع‌تر شود.

## تحلیل

**Sort.** `MessagesController.sortDialogs()` هر فولدر را از `allDialogs` پر می‌کند، و `allDialogs` پیش از آن با
`dialogDateComparator` مرتب شده است (پین‌شده‌ها اول، بعد تازه‌ترین پیام). پس فهرست فولدر از قبل «تازه‌ترین پیام» است و
دقیقاً همین است که با هر پیام کل لیست را جابه‌جا می‌کند. راه درست: یک مرتب‌سازی **پایدار** روی همان فهرست، بعد از
پر شدن آن — پین‌شده‌ها دست‌نخورده، بعد چت‌های نخوانده (بیشترین نخوانده اول)، بعد تاریخ. چون پایدار است، چت‌های با
تعداد نخواندهٔ مساوی ترتیب تاریخ خودشان را نگه می‌دارند و چت خوانده با رسیدن پیام جابه‌جا نمی‌شود.

**پرش لیست.** `DialogsAdapter.updateList()` با `DiffUtil` آپدیت می‌دهد، پس جابه‌جاییِ ردیف‌ها انیمیشن دارد ولی
محتوا زیر انگشت جابه‌جا می‌شود. راه‌حل: پیش از آپدیت، شناسهٔ دیالوگِ ردیف بالای صفحه و آفست آن ذخیره می‌شود و بعد از
آپدیت همان ردیف با همان آفست برگردانده می‌شود. در بالای لیست هیچ چیزی ذخیره نمی‌شود، تا چت تازه مثل همیشه بالای لیست
ظاهر شود.

**نوار تب‌ها.** استیج ۰۶ به هر تب یک گلیف Xtel داد (`Tab.iconRes`)، ولی متن نام هم کنارش کشیده می‌شود. اگر متن تب خالی
شود، عرض تب از `titleWidth` (صفر) + `dp(19)` می‌آید و گلیف وسط تب می‌نشیند — یعنی همان حالت آیکونی Plus، بدون
آداپتر یا ویو تازه. نام فولدر باز در نوار بالا نوشته می‌شود (جای عنوان Xtel) و با انتخاب «All chats» عنوان برند
برمی‌گردد.

**چیزهایی که عمداً اضافه نشد:** «Set as default tab» در این نسخهٔ تلگرام با همان «Reorder» انجام می‌شود (کشیدن فولدر
به جای اول)، پس آوردنش گزینهٔ تکراری می‌شد و بند «بدون تکرار» را نقض می‌کرد. «Mute for…» اضافه شد چون در منوی فولدر
تلگرام نبود.

## پچ

### ۱. `patch_files/files/XtelChatFolders.java` (تکمیل شد)

| عضو | کار |
|-----|-----|
| `SORT_NEWEST` / `SORT_MORE_AND_LAST_SEEN` | دو حالت مرتب‌سازی |
| `sortModeFor` / `rememberSortMode` | ذخیرهٔ حالت هر فولدر با خط `id:mode:name` در `mainPreferences` + کش `SparseArray` |
| `sortDialogs(account, filter, dialogs)` | مرتب‌سازی پایدار: پوشهٔ آرشیو، بعد پین‌شده‌ها، بعد تعداد نخوانده (نزولی)، بعد `last_message_date` |
| `unreadOf(d)` | `unread_count`، و چت «علامت‌خورده به‌عنوان نخوانده» یک حساب می‌شود |
| `iconTabs(account)` / `setIconTabs` | کلید `xtel_folder_icon_tabs` — **پیش‌فرض روشن** (خواستهٔ تصویری کاربر) |

کلید Sort عمداً هم `id` و هم `name` را نگه می‌دارد: اگر فولدری حذف و با همان id دوباره ساخته شود، حالت قبلی به آن
نمی‌چسبد.

### ۲. `apply_patches.py` — بند ۳۳

- `MessagesController.sortDialogs`: یک فراخوانی `XtelChatFolders.sortDialogs(currentAccount, sortingDialogFilter, dialogs)` پس از پر شدن فهرست فولدر.
- `DialogsActivity`:
  - فیلد `xtelBrandTitle` (همان `ssb` برند) برای برگرداندن عنوان؛
  - در `updateFilterTabs`: با حالت آیکونی، متن تب‌ها خالی می‌شود (نام در تب نمی‌آید) و `updateXtelFolderTitle()` هم در پایان ساخت تب‌ها و هم در `switchToCurrentSelectedMode` صدا زده می‌شود؛
  - متد تازهٔ `updateXtelFolderTitle()`: نام فولدر باز را در نوار بالا می‌نویسد و در All chats عنوان برند + گلیف وضعیت را برمی‌گرداند؛
  - منوی فولدر: «Sort: More & Last Seen» / «Sort: newest message» (با Bulletin تأیید)، «Mute for…» (۱ ساعت / ۸ ساعت / ۲ روز روی همهٔ چت‌های فولدر)، و کلید «Show folder names» / «Show only folder icons»؛
  - `reloadViewPageDialogs`: گرفتن لنگر (شناسه + آفست ردیف بالای صفحه) پیش از آپدیت و برگرداندنش ۱۲۰ms بعد.
- `DialogsAdapter`: `xtelDialogIdAt(position)` و `xtelIndexOfDialog(dialogId)` برای همان لنگر.
- `strings.xml`: نُه رشتهٔ تازه (`XtelSortMoreAndLastSeen`، `XtelSortNewest`، `XtelSortUnreadDone`، `XtelSortNewestDone`، `XtelShowFolderNames`، `XtelShowOnlyIcons`، `XtelMute1Hour`، `XtelMute8Hours`، `XtelMute2Days`).

## تست / بررسی انجام‌شده

| بررسی | نتیجه |
|-------|-------|
| `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازهٔ `DrKLO/Telegram` (`378037a`، ۱۳.۴.۰) | **ALL PATCHES APPLIED** |
| `javalang` روی `DialogsActivity.java` (پس از پچ) | parse ok |
| `javalang` روی `DialogsAdapter.java` (پس از پچ) | parse ok |
| `javalang` روی `XtelChatFolders.java` | parse ok |
| `javalang` روی `FiltersSetupActivity.java` | parse ok |
| `python3 patch_files/make_zip.py --check` | `up to date` (۵۱ ورودی) |

**آنچه تست نشد و صریح ثبت می‌شود:** کامپایل واقعی و ساخت APK در این محیط ممکن نیست (JDK/SDK/NDK نیست، `javac`
موجود نیست). `javalang` فقط سینتکس را می‌سنجد، نه تایپ‌ها را. رفتار واقعی — عرض تب‌های آیکونی، برگشتن عنوان برند،
لنگر شدن لیست هنگام پیام تازه، و ترتیب «More & Last Seen» — فقط با نصب APK تازه تأیید می‌شود.

## نتیجهٔ ران قبلی (stage-20)

ران `46651460933` روی `f4864a4` هر سه job را **success** برد و ریلیز **`xtel-24`** ساخته شد:

- [Xtel-arm64-v8a.apk](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-24/Xtel-arm64-v8a.apk) — ۴۴٬۹۷۲٬۱۹۲ بایت
- [Xtel-armeabi-v7a.apk](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-24/Xtel-armeabi-v7a.apk) — ۴۴٬۳۷۴٬۱۸۴ بایت

هفت ردیف فولدر آماده روی همین APK قابل بررسی است.

## باقی‌مانده

- **تأییدنشده (بصری):** تب‌های آیکونی و نام فولدر در نوار بالا؛ منوی Sort و Mute for…؛ برگشتن عنوان Xtel روی All chats؛
  لنگر ماندن لیست هنگام پیام تازه؛ و هفت ردیف فولدر آماده.
- **محدودیت شناخته‌شده:** بج نخواندهٔ فولدرهای باریک‌شده روی دستگاه (Supergroups / Favourites / Owner) همان شمارندهٔ
  فیلتر سروری است، چون تلگرام شمارندهٔ جدا برای فیلتر باریک‌شده ندارد.
- بخش دوم B8 با این مرحله بسته می‌شود؛ آیتم صف بعدی **B9** (مورد ۵: List/Grid + Ghost Mode) است.
