# stage-08 — نام Xtel ثابت در نوار بالا + QR پروکسی روی صفحهٔ خوش‌آمد

- **تاریخ:** 2026-11-29
- **کامیت:** کامیت جاری
- **وضعیت:** تمام‌شده — موارد ۱۲ و ۲

## کار انجام‌شده

### ۱۲ — نام Xtel ثابت + نماد وضعیت
- در `ActionBar.setTitleOverlayText`: وقتی `titleId` یکی از `Updating` / `Connecting` / `WaitingForNetwork` / `ConnectingToProxyWithDots` است، بهجای جایگزینی تیتر با متن وضعیت، تیتر (Xtel) می‌ماند و یک گلیف در سمت راست تیتر نشان داده می‌شود:
  - `loading_animation` (نقطه‌های چرخان) برای Updating/Connecting/Waiting
  - `outline_shield_plain_24` (سپر) برای Connecting to Proxy، با tint از `Theme.key_actionBarDefaultSubtitle`
- با برگشت به وضعیت عادی (`title == null`)، گلیف پاک و `lastRightDrawable` (وضعیت ایموجی کاربر) باز می‌گردد.
- `additionalSubTitleOverlayContainer` (لینک «Setup proxy») دست‌نخورده ماند.

### ۲ — اسکن QR پروکسی روی صفحهٔ خوش‌آمد
- `XtelWelcomeView` یک دکمهٔ «Scan QR Code» در بالای صفحه گرفت که `CameraScanActivity.showAsSheet(activity, …, TYPE_QR, …)` را باز می‌کند و لینک `t.me/proxy` / `tg://proxy` / `socks` / `webproxy` را به `AndroidUtilities.handleProxyIntent` می‌دهد (همان منطق `ProxyListActivity.scanProxyQr`).
- اسپلش از ۲٫۲s به ۴s افزایش یافت و با تپ روی فضای خالی زودتر کنار میرود، تا کاربر فرصت اسکن داشته باشد.

## بررسی انجام‌شده
- پچ روی کلون تازهٔ `21f7d10` تا `ALL PATCHES APPLIED` رفت.
- پارس سینتکس جاوای `ActionBar.java` و `XtelWelcomeView.java` با `javalang` سالم بود.
- کامپایل اندروید انجام نشد (SDK/NDK نیست).

## باقی‌مانده
- هیچ‌یک برای این دو مورد نماند؛ هر دو ✅ شدند.
- مراحل بعدی: B3 (Xtel Settings)، B4 (اکشن جدید نوار Select)، B7 (باگ آیکون)، B8 (فولدرها/Sort)، B9 (List/Grid + Ghost)، B10 (منوی پیام Plus).
