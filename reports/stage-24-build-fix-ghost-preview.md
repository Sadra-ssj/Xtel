# stage-24 — رفع شکست بیلد stage-23 و بازبینی دوبارهٔ امضاها

- **تاریخ:** ۲۰۲۶-۱۲-۰۲
- **شمارهٔ بیلد:** ران `46836890889` (بیلد `#27`) روی `ac38139` — **failure** (۳/۳ قرمز)
- **موارد چک‌لیست:** ۴، ۵ ( همچنان 🟡 تا تأیید بصری)

## هدف

بیلد CI روی کامیت stage-23 قرمز شد؛ در این مرحله بدون عوض‌کردن ترتیب صف، پچ با چشم تازه بازبینی و
علت شکست رفع می‌شود و هر جای شکننده یا اضافی ساده‌تر می‌شود.

## تحلیل (لاگ واقعی)

لاگ‌ها از شاخهٔ `ci-log-arm64-v8a` (`gradle.tail.log`) و وضعیت جاب گرفته شد
(`status.txt`: `run_id=46836890889`, `commit=ac381395`, `abi=arm64-v8a`, `job_status=failure`).

گام شکست‌خورده: `Build release APK (arm64-v8a only)` →
`> Task :TMessagesProj:compileReleaseJavaWithJavac FAILED`. خطاها فقط در یک فایل بودند:

```
src/main/java/org/telegram/ui/XtelGhostPreview.java:14: error: cannot find symbol
  import org.telegram.messenger.ConnectionsManager;
                               ^ symbol: class ConnectionsManager
                                 location: package org.telegram.messenger
src/main/java/org/telegram/ui/XtelGhostPreview.java:51: error: cannot find symbol
  private final int classGuid = ConnectionsManager.generateClassGuid();
                                 ^ symbol: variable ConnectionsManager
```

**ریشه:** در تلگرام ۱۳.۴.۰ (`DrKLO/Telegram` @ `378037a`) کلاس `ConnectionsManager` در
`org.telegram.tgnet.ConnectionsManager` است، نه `org.telegram.messenger`. بقیهٔ ۵۲ ورودی پچ سالم
کامپایل شدند؛ هیچ خطای دیگری در لاگ نبود.

## پچ

- `patch_files/files/XtelGhostPreview.java`
  - `import org.telegram.messenger.ConnectionsManager;` → `import org.telegram.tgnet.ConnectionsManager;`
    (امضاهای تأییدشده در سورس ۱۳.۴.۰: `generateClassGuid()` استاتیک در همان کلاس، خط ۱۰۷۶).
  - ساده‌سازی: `SpannableStringBuilder` + `ForegroundColorSpan` حذف شد؛ رنگ متن فقط از
    `rowText.setTextColor(key_dialogTextBlack)` می‌آید، پس اسپن تکراری بود (و بلوک `try/catch` دورش
    هم بی‌مصرف). ایمپورت‌های بی‌استفاده (`DialogInterface`, `TextUtils`, `SpannableStringBuilder`,
    `Spanned`, `ForegroundColorSpan`) حذف شدند.
  - `org.telegram.messenger.FileLog.e(e)` → ایمپورت `FileLog` و صدا زدن کوتاه.
  - امضای `loadMessages(...)` (۱۶-آرگومانی) با سورس ۱۳.۴.۰ تطبیق داده شد:
    `(dialogId, mergeDialogId, loadInfo, count, max_id, offset_date, fromCache, midDate, classGuid,
    load_type, last_message_id, mode, threadMessageId, replyFirstUnread, loadIndex, isTopic)` — فراخوانی
    فعلی درست است؛ `messagesDidLoad` هم آرگومان یازدهم (`args[10]`) را `classGuid` می‌فرستد و
    `loadingMessagesFailed` آرگومان اول را `classGuid` — فیلترها درست‌اند.
- `patch_files/files/XtelGridView.java`
  - شرط بی‌معنی `if (displaySize.x > 0 && dp(112) > 0)` حذف شد؛ محاسبهٔ ستون‌ها یک خط شد:
    `Math.max(2, Math.min(4, AndroidUtilities.displaySize.x / AndroidUtilities.dp(112)))`
    (۲ ستون روی گوشی باریک، تا ۴ روی تبلت).

## بررسی انجام‌شده

- `python3 patch_files/apply_patches.py /tmp/tg patch_files/files` روی کلون تازهٔ ۱۳.۴.۰ →
  **ALL PATCHES APPLIED** (۵۳ ورودی، هیچ رشتهٔ گم‌شده‌ای نبود).
- `javalang` روی شش فایل: `XtelGridView.java`، `XtelGhostPreview.java`، `XtelSettingsActivity.java`،
  `DialogsActivity.java`، `DialogCell.java`، `XtelChatFolders.java` → **parse ok**.
- تطبیق نمادها با سورس واقعی ۱۳.۴.۰ (grep):
  - `org.telegram.tgnet.ConnectionsManager.generateClassGuid()` ✓
  - `MessagesController.loadMessages(…, boolean isTopic)` ✓ و `isDialogMuted(long, long)` ✓
  - `NotificationCenter.messagesDidLoad` / `loadingMessagesFailed` ✓
  - `BackupImageView.setForUserOrChat(TLObject, AvatarDrawable)` و `setRoundRadius(int)` ✓
  - `AvatarDrawable.setRoundRadius(int)` ✓، `AndroidUtilities.bold()` ✓، `ThemeBind.textColor` / `backgroundColor` ✓
  - `Theme.createRoundRectDrawable(int, int)` → `ShapeDrawable` ✓، کلیدهای
    `key_chats_name` / `key_chats_unreadCounter[Muted|Text]` / `key_dialogTextBlack|Gray2|Gray3` ✓
  - `LocaleController.formatDateChat(long)` ✓، `DialogObject.getPeerDialogId(TLRPC.Peer)` ✓،
    `ChatActivity(Bundle)` ✓، `AlertDialog.Builder.setView(View)` ✓، `DialogCell.getDialogId()` ✓
  - رشته‌های `Close` و `FromYou` در `values/strings.xml` موجودند ✓ و رشته‌های تازهٔ Xtel با پچ اضافه می‌شوند.
- `python3 patch_files/make_zip.py` → ۵۳ ورودی؛ `--check` → `up to date`.
- کامپایل/ساخت APK در این محیط ممکن نیست (SDK/NDK نیست)؛ صحت با اعمال پچ + پارس سینتکس + تطبیق نماد
  سنجیده شد و همین‌طور گزارش می‌شود.

## مانده (تأییدنشده)

- ران تازهٔ CI روی همین کامیت باید سبز شود؛ نتیجه و شمارهٔ ریلیز (`xtel-27`) در گزارش بعدی ثبت می‌شود.
- تأیید بصری stage-23 (خانه‌های مربعی، Layout، شیت Ghost و فعال‌نشدن Seen، نام فولدر در نوار بالا،
  منوی سه‌نقطه) پس از نصب APK تازه.
