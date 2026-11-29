# stage-03 — ورود صورتی، QR پروکسی، آیکون‌های Chat Settings

- **تاریخ:** 2026-11-28
- **کامیت:** `b6ffa83` — Brand the login steps pink, add proxy QR scan and colourful chat setting icons
- **وضعیت:** تمام‌شده (به‌جز بخشی از مورد ۲ و ۳)

## کار انجام‌شده

### رنگ ورود (مورد ۲)
- شش کلید `ThemeColors` که آبی بودند به صورتی تغییر کردند: `key_chats_actionBackground`، `key_chats_actionPressedBackground`، `key_login_progressInner/Outer`، `key_windowBackgroundWhiteLinkText`، `key_changephoneinfo_image2`.
- `TELEGRAM_COLOR` و رنگ دکمهٔ استیکرها هم صورتی شدند تا هیچ آبی در مراحل ورود نماند.

### QR پروکسی (مورد ۲)
- در `ProxyListActivity`: ردیف `Scan QR Code` + متد `scanProxyQr()` با `CameraScanActivity.showAsSheet(..., TYPE_QR, ...)`.
- لینک‌های `t.me/proxy?`، `t.me/socks?`، `t.me/webproxy?` و معادل `tg://` پذیرفته و به `AndroidUtilities.handleProxyIntent` سپرده می‌شوند.

### آیکون‌های Chat Settings (مورد ۳)
- سه ردیف با رنگ اختصاصی: تغییر پس‌زمینه (طلایی `0xffd4a017`)، تغییر تم (برنزی `0xffb87333`)، ساخت تم جدید (بنفش `0xff8e44ad`).
- `setColors(-1, …)` تا با عوض شدن تم، رنگ آیکون به آبی برنگردد.

## بررسی انجام‌شده
- پچ روی کلون تازه اعمال شد؛ تطابق دقیق رشته‌ها (هر تغییر با `replace_exact`) بدون خطا.
- کامپایل اندروید انجام نشد.

## باقی‌مانده (به BACKLOG منتقل شد)
- اسکن QR روی خود صفحهٔ خوش‌آمد → B2.
- باگ پاک‌شدن آیکون بعد از تغییر آیکون → B7.
