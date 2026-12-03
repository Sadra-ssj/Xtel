# stage-29 — مورد ۱۹ (بخش ۱): Recent Actions و Add Members در سه‌نقطهٔ هدر چت

- تاریخ: 2026-12-03
- کامیت: کامیت جاری روی `main` (پس از `3692d3a`)
- موارد چک‌لیست: ۱۹ (از ❌ به 🟡)، ۸ و ۲۰ (پیوسته)
- پچ: بند ۳۳ در `patch_files/apply_patches.py`
- فایل دست‌خورده در سورس: `ChatActivity.java` (فقط همین یک فایل)

## ۱) هدف

کاربر خواست مورد ۱۹ با «همان مسیرهای موجود و شرط ادمین» شروع شود: دو گزینهٔ
**Recent Actions** و **Add Members** به سه‌نقطهٔ هدر صفحهٔ چت وصل شوند و پچ، گزارش، زیپ،
کامیت و بیلد هم همان‌جا داده شود. سه گزینهٔ دیگر این مورد (Add to Favorites، Add to Folder،
Go to first message) در تلگرام ۱۳.۴.۳ اصلاً وجود ندارند و ساختن‌شان مرحلهٔ جداگانه است.

## ۲) تحلیل — ممیزی دوبارهٔ ۱۳.۴.۳ (`ac44f6f`)

| گزینه | جای فعلی در تلگرام | تصمیم |
|--------|--------------------|--------|
| Recent Actions | `ChatEditActivity` خط ۱۲۹۵: `presentFragment(new ChannelAdminLogActivity(currentChat))`، فقط برای `ChatObject.isChannel(currentChat) \|\| currentChat.gigagroup`. ردیف `recentActionsRow` در `ChatUsersActivity` در ۱۳.۴.۳ **کامنت شده** (خط ۵۳۶)، پس آن مسیر مرده است. | وصل در هدر با همان اکتیویتی و شرط ادمین |
| Add Members | `ProfileActivity.openAddMember()` خط ۸۲۶۰: `GroupCreateActivity` با `addToGroup`/`chatId`، `setInfo(chatInfo)`، `setIgnoreUsers` و `setDelegate2` → `MessagesController.addUsersToChat(...)` | همان بلوک در `ChatActivity` |
| Unmute / Boost Channel / Clear History | از قبل در هدر چت (`muteItem`، `boost_group`، `clear_history`) | دست‌نخورده |

چیزهایی که بررسی و رد شد:

- هدر چت تلگرام **هیچ‌کدام** از این دو را ندارد، پس اضافه‌کردن‌شان تکرار گزینهٔ اصلی نیست.
- `ChannelAdminLogActivity` در پکیج `org.telegram.ui` است، همان پکیج `ChatActivity`؛
  `GroupCreateActivity` هم همین‌طور. پس **هیچ import تازه‌ای لازم نیست**.
- ایمپورت‌های لازم برای بلوک Add Members از قبل در `ChatActivity` هستند:
  `android.os.Bundle` (خط ۶۲)، `androidx.collection.LongSparseArray` (خط ۱۱۶)،
  `org.telegram.tgnet.TLObject` (خط ۲۱۲). فیلدهای `currentChat` (خط ۴۱۲) و
  `chatInfo` (خط ۱۰۲۰) هم موجودند.
- شناسه‌های هدر: ۳۰–۳۳ (`bot_help`…`video_call`) و ۷۰–۷۱ (`open_direct`، `remove_fee`) پر بودند،
  بازهٔ ۸۰–۹۹ خالی بود → `xtel_recent_actions = 80` و `xtel_add_members = 81`.
- رشته‌ها و آیکون‌های تازه لازم نیست: `R.string.EventLog` = «Recent Actions»،
  `R.string.GroupAddMembers` = «Add Members»، `R.drawable.msg_log` و `R.drawable.msg_contact_add`
  همه در ۱۳.۴.۳ هستند.
- `MessagesController.addUsersToChat` هر سه callback را با `!= null` صدا می‌زند (خط ۱۳۶۶۸)،
  پس پاس‌دادن `null` برای `onAddUser`/`onRestricted` امن است؛ در `onComplete` خود چت
  `loadFullChat(currentChat.id, 0, true)` صدا زده می‌شود تا `chatInfo.participants` تازه شود.

## ۳) پچ (بند ۳۳ در `apply_patches.py`)

چهار `replace_exact` روی `ChatActivity.java`، هر کدام با شمارش دقیق ۱:

1. **ثابت‌ها**، بعد از `boost_group = 29`:
   `xtel_recent_actions = 80` و `xtel_add_members = 81`.
2. **ساخت آیتم‌های منو**، قبل از `translateItem = headerItem.lazilyAddSubItem(translate, …)`:
   - `Recent Actions` فقط اگر `currentChat != null && chatMode != MODE_SAVED` و
     `(ChatObject.isChannel(currentChat) || currentChat.gigagroup)` و
     `(currentChat.creator || ChatObject.hasAdminRights(currentChat))` — یعنی همان شرط ادمین.
   - `Add Members` فقط اگر `currentChat != null && chatMode != MODE_SAVED && ChatObject.canAddUsers(currentChat)`
     (شرط دعوت خود تلگرام؛ برای کانال همان `admin_rights.invite_users`).
3. **کلیک**، قبل از شاخهٔ `clear_history || delete_chat || auto_delete_timer`:
   `xtel_recent_actions` → `presentFragment(new ChannelAdminLogActivity(currentChat))`،
   `xtel_add_members` → `xtelOpenAddMember()`.
4. **متد `xtelOpenAddMember()`**، قبل از `fillMessageMenu(`: همان بلوک `ProfileActivity.openAddMember()`
   بدون بخش‌های مخصوص پروفایل — `GroupCreateActivity` با `addToGroup=true` و `chatId`،
   `setInfo(chatInfo)`، `setIgnoreUsers` از `chatInfo.participants`، و
   `setDelegate2` → `addUsersToChat(currentChat, ChatActivity.this, users, fwdCount, null, null, → loadFullChat)`.

هیچ گزینهٔ اصلی حذف یا تغییر نکرد؛ فقط دو زیرآیتم به منو اضافه شد. افکت/انیمیشن تازه‌ای اضافه نشد
(منوی خود تلگرام انیمیشن دارد)، پس مورد ۸ (طراحی مینیمال) دست‌نخورده است.

## ۴) بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازهٔ
  `DrKLO/Telegram` (`ac44f6f`) → **`ALL PATCHES APPLIED`** (۳۳ بند، بدون خطا).
- `javalang.parse.parse` روی `ChatActivity.java` (۴۹٬۲۴۶ خط) → **ok** (سینتکس سالم).
- بازبینی متن پچ: ثابت‌ها در ۱۷۰۴–۱۷۰۵، شاخه‌های کلیک در ۳۹۵۰–۳۹۵۵،
  ساخت منو در ۴۵۱۱–۴۵۱۴، متد در ۴۷۲۵۴.
- `python3 patch_files/make_zip.py` → ۵۳ ورودی، و `--check` → **`up to date`**.
- **کامپایل اندروید در این محیط ممکن نیست** (SDK/NDK نیست)؛ پس این مرحله هم فقط با
  اعمال پچ + پارس جاوا + هم‌گامی زیپ سنجیده شد. تأیید واقعی با APK بیلدشده است.

## ۵) باقی‌مانده

- **سه گزینهٔ دیگر مورد ۱۹** که در تلگرام ۱۳.۴.۳ وجود ندارند و باید ساخته شوند:
  Add to Favorites، Add to Folder، Go to first message (مرحلهٔ بعد همین مورد است).
- تأیید بصری: باز شدن Recent Actions برای ادمین و Add Members برای عضو دارای حق دعوت،
  و نبودن‌شان برای عضو معمولی.
- بیلد: مارکر ورک‌فلو به `stage 29` رسید؛ بیلد با پوش همین کامیت شروع می‌شود و نتیجه‌اش
  در `PROGRESS.md`/گزارش بعدی ثبت می‌شود (بیلد ~۱ ساعت است و در همین نوبت منتظرش نمی‌مانیم).
