# Xtel — گزارش پیشرفت کار

این پوشه حافظهٔ پروژه است: هر مرحله یک فایل `stage-NN-*.md` دارد و این فایل فهرست آن‌هاست.
هدف: هیچ مرحله‌ای به‌خاطر چک‌لیست‌نشدن یا ثبت‌نشدن، فراموش یا نادیده گرفته نشود.

## پروتکل (برای هر جلسهٔ کاری)

**قبل از شروع:**
1. همین فایل را بخوان و آخرین مرحله را ببین.
2. `reports/BACKLOG.md` را بخوان (کار باقی‌ماندهٔ مرتب).
3. `CHECKLIST.md` را بخوان (۲۰ مورد PDF مرجع + وضعیت).

**بعد از پایان هر مرحله، در همان کامیت:**
1. فایل `reports/stage-NN-عنوان.md` بساز (شمارهٔ بعدی، سه‌رقمی: `stage-08`).
2. جدول پایین همین فایل به‌روز شود.
3. وضعیت سطرهای مربوط در `CHECKLIST.md` عوض شود.
4. آیتم‌های انجام‌شده از `BACKLOG.md` حذف یا ✅ شوند.

**قواعد سخت:**
- هیچ تغییری در `patch_files/` بدون گزارش مرحله کامیت نمی‌شود.
- فایل‌های قدیمی گزارش‌ها بازنویسی یا حذف نمی‌شوند؛ گزارش تازه با تاریخ جدید اضافه می‌شود.
- اگر مرحله‌ای نیمه‌کاره ماند، در گزارش با «نیمه‌کاره» و فهرست کار باقی‌مانده ثبت شود؛ وگرنه دفعهٔ بعد فراموش می‌شود.

## فهرست مراحل

| [stage-68](stage-68-release-pipeline-audit.md) | 2026-12-03 | ممیزی ثبت شد؛ اصلاح workflow مسدود | کشف امکان انتشار تک-ABI، fallback مبهم APK، نبود Preflight در Release و ریسک نگهداری کلید امضا در Git history | PDF-02، PDF-19، PDF-20 |

| [stage-67](stage-67-release42-java-compile-fixes.md) | 2026-12-03 | Patch Validation #43 موفق | رفع drawableهای ناموجود، عنوان دیالوگ و import اسکنر QR؛ preflight روی upstream سبز شد | PDF-02، PDF-19؛ کامپایل Gradle و تولید APK دو ABI هنوز تأییدنشده |

| مرحله | تاریخ | کامیت | کار انجام‌شده | موارد چک‌لیست |
|-------|-------|-------|----------------|----------------|
| [stage-66](stage-66-fix-proxy-quote-escaping-build41.md) | 2026-12-03 | در حال اجرا | اصلاح تولید کوتیشن Java در پچ Proxy؛ Run 41 علت را در DialogsActivity آشکار کرد | PDF-10؛ Release Build مجدد در انتظار CI |
| [stage-65](stage-65-fix-pdf03-sort-brace-build-blocker.md) | 2026-12-03 | `b0292cb` | حذف brace اضافه در تزریق sort مورد PDF-03؛ Run 41 دیگر خطای MessagesController را نشان نداد | PDF-03؛ تأیید نهایی پس از بیلد کامل |
| [stage-64](stage-64-localized-forward-search.md) | 2026-12-03 | `9168404` | بومی‌سازی placeholder جست‌وجوی Forward sheet | PDF-20 audit (Patch Validation Run 37 سبز؛ APK compile مانده) |
| [stage-63](stage-63-rtl-menu-alignment.md) | 2026-12-03 | 3ed9489 | اصلاح چیدمان داخلی Side Menu برای RTL و جست‌وجوی case-insensitive مستقل از locale | PDF-20 audit (patch validation Run 36 سبز) |
| [stage-62](stage-62-stream-registry-account-scope.md) | 2026-12-03 | c18aaa0 | رفع collision استریم فایل بین اکانت‌ها با کلید ترکیبی account/document | PDF-20 audit (patch validation Run 36 سبز) |
| [stage-61](stage-61-chat-overflow-actions.md) | 2026-12-03 | 74e8809 | افزودن Recent Actions، Add Members، Add to Folder، Favorites و First Message به منوی چت | PDF-19 (patch validation Run 33 سبز) |
| [stage-60](stage-60-rich-text-entry.md) | 2026-12-03 | 7af617b | آشکارسازی مسیر Rich Text/Article در attachment menu با نام واضح | PDF-18 (patch validation Run 32 سبز) |
| [stage-59](stage-59-grid-top-inset.md) | 2026-12-03 | 109cd77 | همگام‌سازی padding بالای Grid با DialogsRecyclerView برای جلوگیری از پوشاندن action bar | PDF-17 (patch validation Run 32 سبز) |
| [stage-58](stage-58-select-toolbar-actions.md) | 2026-12-03 | c11d6c8 | افزودن Save to Saved Messages و Forward without quoting به نوار انتخاب پیام | PDF-16 (patch validation Run 32 سبز) |
| [stage-57](stage-57-side-menu-wallet-folders.md) | 2026-12-03 | 993e35c | افزودن Wallet شرطی و عنوان Chat Folders به منوی کناری سمت چپ | PDF-15 (patch validation run 29 سبز) |
| [stage-56](stage-56-delete-chat-draft-audit.md) | 2026-12-03 | f513ce2 | بازبینی مسیر حذف چت و پاک‌سازی draft محلی/سرور و metadata مرتب‌سازی | PDF-14 (static audit؛ Run 28 سبز؛ runtime مانده) |
| [stage-55](stage-55-compact-folder-tabs-title.md) | 2026-12-03 | 58edaca | فشرده‌سازی تب‌های فولدر و نمایش نام فولدر فعال کنار Xtel با اندازهٔ ۵۰٪ | PDF-13 (patch validation run 28 سبز) |
| [stage-54](stage-54-forward-sheet-folder-glyphs.md) | 2026-12-03 | `8293c2b` | یکسان‌سازی آیکون‌های فولدر در Forward sheet با glyphهای واقعی Xtel و اصلاح نمایش نشانگر Ghost | PDF-10، PDF-12 (patch validation run 26 سبز) |
| [stage-53](stage-53-search-hamburger-overlap.md) | 2026-12-03 | `9a08ba0` | جلوگیری از پوشاندن hamburger و اکشن‌های نوار بالا توسط Search بازشده | PDF-11 (patch validation run 25 سبز) |
| [stage-52](stage-52-topbar-ghost-proxy-controls.md) | 2026-12-03 | `3da0ed9` | نشانگر Ghost در نوار بالا و toggleهای Proxy/Ghost در منوی سه‌نقطه؛ ثبت محدودیت Play Protect | PDF-08 تا PDF-10 (patch validation run 25 سبز؛ APK compile مانده) |
| [stage-51](stage-51-full-width-layout-redesign.md) | 2026-12-03 | `eed46c8` | اعمال عرض نهایی پیش از محاسبهٔ محتوا، یکسان‌سازی inset متن/حباب، وسط‌چین‌کردن مدیای حفظ‌کنندهٔ نسبت | PDF-07 (patch validation run 22 سبز؛ APK compile مانده) |
| [stage-50](stage-50-central-xtel-settings.md) | 2026-12-03 | `7f2b88f` | تجمیع تنظیمات اختصاصی، تنظیم پیش‌فرض سراسری sort/layout، انتخاب آیکون و refresh هنگام بازگشت به چت‌ها | PDF-06 (patch validation سبز؛ APK compile مانده) |
| [stage-49](stage-49-plus-forward-without-quote.md) | 2026-12-03 | `ff0ad01` | افزودن فقط اکشن Plus غایب: Forward without quoting با drop_author، در مسیر تک‌مقصد و چندمقصد | PDF-05 (patch validation سبز؛ APK compile مانده) |
| [stage-48](stage-48-grid-ghost-preview.md) | 2026-12-03 | `799460a` | بازطراحی Grid چهار/پنج‌ستونه، آیکون مستقل پیش‌نمایش، مدیریت چرخهٔ عمر Ghost Preview | PDF-04 (patch validation سبز؛ APK compile مانده) |
| [stage-47](stage-47-pdf03-visit-frequency-sort.md) | 2026-12-03 | `29f20a9` | جایگزینی unread-first با ثبت visit count/last visit؛ Sort پیش‌فرض More & Last Seen و گزینهٔ newest؛ اصلاح زمان‌بندی sort و anchor آیکون B12 | PDF-01 تا PDF-03 (patch validation سبز؛ APK build در حال اجرا) |
| [stage-46](stage-46-splash-login-lifecycle-and-proxy-qr.md) | 2026-12-03 | `a341c4e` | یکپارچه‌سازی QR پروکسی، اصلاح چرخهٔ عمر انیمیشن خوش‌آمد و پوشش رنگ‌های آبی پاستلی در تم ورود | PDF-02 (در انتظار CI) |
| [stage-45](stage-45-pdf20-baseline-icon-refinement.md) | 2026-12-03 | `b90232c` | ثبت PDF جدید ۲۰ موردی به‌عنوان صف مرجع مستقل؛ تحلیل مورد ۱؛ مولد تکرارپذیر آیکون و اصلاح foreground سه تم | PDF-01 (در انتظار CI) |
| [stage-01](stage-01-branding-core.md) | 2026-11-28 | `3e58786` | پکیج مستقل، نام، وردمارک، اسپلش، صورتی | ۱ (اولیه)، ۲، ۳، ۱۲ |
| [stage-02](stage-02-icon-redraw.md) | 2026-11-28 | `085af80` `c4ebb37` | بازطراحی آیکون: راکت → هواپیمای کاغذی | ۱ |
| [stage-03](stage-03-login-proxy-settings.md) | 2026-11-28 | `b6ffa83` | صورتی کامل ورود، QR پروکسی، آیکون‌های Chat Settings | ۲، ۳ |
| [stage-04](stage-04-search-bar.md) | 2026-11-28 | `c7b025e` | حذف کادر سرچ دائمی + ذره‌بین بالا | ۱۳ |
| [stage-05](stage-05-forward-sheet.md) | 2026-11-28 | `58fb45f` | شیت انتخاب فولدر پیش از فوروارد | ۱۴ |
| [stage-06](stage-06-folder-glyphs-draft-menu-bar.md) | 2026-11-29 | `0df3031` | آیکون تب فولدرها، draft سرور، منوی کناری، نوار شناور، آیکون بزرگ‌تر | ۱۵، ۱۶، ۱۷، ۱۸، ۱ |
| [stage-07](stage-07-checklist-and-report-system.md) | 2026-11-29 | `2b35059` + کامیت جاری | چک‌لیست واقعی ۱۸ موردی از PDF + سامانهٔ گزارش | — |
| [stage-08](stage-08-topbar-status-and-welcome-qr.md) | 2026-11-29 | `18489ec` | نام Xtel ثابت + گلیف وضعیت؛ QR پروکسی روی اسپلش | ۲، ۱۲ |
| [stage-09](stage-09-settings-selectall-icon.md) | 2026-11-29 | `50b5911` | Xtel Settings page، Select All، default icon alias | ۳ (جزئی)، ۷، ۱۷، ۱۸ |
| [stage-10](stage-10-state-freeze.md) | 2026-11-29 | `394f985` | ذخیرهٔ دائمی ۱۸ مورد در `docs/`، قفل صف کار، ثبت علت واقعی بیلد | — |
| [stage-11](stage-11-search-strip-fix.md) | 2026-11-29 | `1bd7a56` | ثبت ایرادهای کاربر (D1–D6) + تعمیر D1: آزادسازی ارتفاع کادر سرچ | ۱۳ |
| [stage-12](stage-12-scroll-math-topbar-pink.md) | 2026-11-29 | `74009f5` | تکمیل ریاضی اسکرول (D1)، صورتی‌سازی کل جدول رنگ (R2/D2)، گلیف وضعیت رنگی متحرک + سپر، دکمهٔ منو در چپ، هدر پروفایل (D5/D7) | ۲، ۱۲، ۱۳، ۱۷ |
| [stage-13](stage-13-ci-verification.md) | 2026-11-30 | `6cbecae` | کانال گزارش بیلد (`ci-log-*`) برای خواندن نتیجه بدون دسترسی به Actions؛ تلاش برای تأیید بیلد — **ران نشد** | — |
| [stage-14](stage-14-ci-log-mirror.md) | 2026-11-30 | `76c531d` | آینه‌کردن وضعیت و لاگ هر job در `main/ci` تا از این محیط خواندنی باشد (ضد حلقه، ۵ تلاش push) | — |
| [stage-15](stage-15-local-compile-verification.md) | 2026-11-30 | `f1cca8e` | تأیید محلی کامپایل: `:TMessagesProj:compileReleaseJavaWithJavac` و `:TMessagesProj_App:processAfatReleaseResources` هر دو **BUILD SUCCESSFUL** | — |
| [stage-16](stage-16-ci-run-green.md) | 2026-11-30 | `0f5261f` | ران `46407008695` روی `76c531d` **success** (۳/۳ job)، ریلیز `xtel-18` با دو APK امضاشده؛ علت توقف = مخزن خصوصی + سهمیهٔ Actions | ۱۹ |
| [stage-17](stage-17-splash-and-zip-sync.md) | 2026-11-30 | `4d8e6de` | ریشهٔ آبی‌های باقی‌مانده: `Xtel-patch.zip` کهنه (پچ R2 نداشت) → بازسازی زیپ + `make_zip.py --check`؛ اسپلش Xtel جای لوگوی تلگرام؛ ثبت موارد ۲۰–۲۴ | ۲۰، ۲۱ |
| [stage-18](stage-18-full-width-messages.md) | 2026-11-30 | `003642c` | B5: پیام‌های تمام‌عرض؛ `XtelFullWidth` + سوییچ واقعی در Xtel Settings + عرض یکسان برای متن/عکس/ویدئو/فایل/لینک | ۹، ۷ |
| [stage-20](stage-20-ready-made-folders.md) | 2026-12-01 | کامیت جاری | B8 بخش ۱: هفت فولدر آماده در صفحهٔ Folders (Users/Groups/Supergroups/Channels/Bots/Favourites/Owner) + باریک‌کردن محلی سوپرگروه/فِیوریت/اونر در `includesDialog` | ۴، ۲۲ |
| [stage-21](stage-21-folder-sort-and-icon-tabs.md) | 2026-12-01 | کامیت جاری | B8 بخش ۲: Sort هر فولدر «More & Last Seen» / «newest message» + لنگر شدن لیست هنگام پیام تازه + منوی فولدر (Sort، Mute for…) + تب‌های آیکونی با نام فولدر در نوار بالا | ۴، ۲۲ |
| [stage-22](stage-22-icon-tabs-keep-name.md) | 2026-12-01 | کامیت جاری | B8: تب آیکونی نام کامل فولدر را روی `Tab.title` نگه می‌دارد (خواندهٔ TalkBack و حالت ویرایش) و فقط گلیف را می‌کشد؛ گلیف/حالت آیکونی با `setXtelFolderGlyph` هم‌زمان و عرضِ گلیف در `allTabsWidth` اصلاح شد | ۴، ۲۲ |
| [stage-24](stage-24-build-fix-ghost-preview.md) | 2026-12-02 | کامیت جاری | رفع شکست بیلد `#27` (`46836890889`): `ConnectionsManager` در ۱۳.۴.۰ در `org.telegram.tgnet` است؛ ایمپورت `XtelGhostPreview` اصلاح شد، اسپن و ایمپورت‌های اضافی حذف شدند، شرط بی‌معنی ستون‌های گرید ساده شد، و همهٔ امضاها/کلیدهای ریسورس دوباره با سورس ۱۳.۴.۰ تطبیق داده شدند | ۴، ۵ |
| [stage-23](stage-23-grid-and-ghost-mode.md) | 2026-12-02 | B9: مدل Grid (پروفایل مربعی + نام زیر تصویر + بج نخوانده) با خواندن ردیف‌های همان لیست، کلید Layout در منوی فولدر، Ghost Mode با شیت ۲۰ پیامی بدون Seen، رفع نام اشتباه فولدر در نوار بالا هنگام عوض‌کردن تب، و حذف Contacts/Calls/New Group از منوی سه‌نقطه | ۴، ۵ |
| [stage-25](stage-25-ci-green-xtel-28.md) | 2026-12-02 | — | ران `46847338671` روی `bc2c4b2` **success** (۳/۳) و ریلیز `xtel-28` با دو APK امضاشده؛ ثبت نتیجهٔ بیلد stage-24 | ۴، ۵ |
| [stage-26](stage-26-plus-message-details.md) | 2026-12-02 | کامیت جاری | B10 (مورد ۶): آیتم «Message details» در منوی پیام کانال، از Plus (تلگرام فقط آمار ادمین دارد)؛ شمارنده‌ها از خود لیست، بدون درخواست تازه | ۶ |
| [stage-27](stage-27-b6-cancel-audit.md) | 2026-12-02 | `78afb25` | ممیزی مسیر لغو دانلود ویدئو: `ChatMessageCell`، `FileLoader` و پرچم `loadingCancelled`؛ بازتولید دستگاهی هنوز لازم است و پچ حدسی اعمال نشد | ۸ |
| [stage-28](stage-28-ci-patch-archive-source-of-truth.md) | 2026-12-02 | `a20de41` / `b4b43c9` | ورک‌فلو پیش از بیلد، زیپ پچ را از `patch_files/` بازسازی و با `--check` تأیید می‌کند تا پچ کهنه وارد APK نشود | — |
| [stage-29](stage-29-launcher-icon-themes.md) | 2026-12-02 | `ceedc35` / `4f85a26` / `f414550` | B12: سه آیکون Gold/Bronze/Purple با foreground ثابت Xtel، گرادیان‌های جدا، aliasهای لانچر و fallback نسخه‌های قدیمی؛ تأیید CI و گوشی مانده | ۲۳ |
| [stage-30](stage-30-avatar-share-menu.md) | 2026-12-02 | `ee9985e` / `2610781` / `b8ad11c` | B13: تپ روی آواتار → منوی Share/Copy/Direct Share؛ منوی long-press حفظ شد؛ تست CI و دستگاه مانده | ۲۴ |
| [stage-31](stage-31-patch-validation-pass.md) | 2026-12-02 | `50a0fc8` / `0ca28e1` | CI validation سبز: syntax پایتون، بازسازی ZIP، اعمال کامل پچ با exact-match و parse منابع XML آیکون‌های جدید | ۲۳، ۲۴ |
| [stage-32](stage-32-patch-archive-sync.md) | 2026-12-02 | `d2a3fec` / `b329809` | ZIP بازسازی‌شده از `patch_files/` با CI به شاخه برگشت داده شد؛ retry/rebase برای push هم‌زمان اضافه شد | — |
| [stage-33](stage-33-deterministic-patch-zip.md) | 2026-12-02 | `e8484f1` / `4760ef6` / `c78dcb1` / `a788a02` | ZIP با timestamp/metadata ثابت بازتولیدپذیر شد؛ دو ساخت پیاپی در CI با `cmp` یکسان بودند و آرشیو commitشده همگام ماند | — |
| [stage-34](stage-34-b6-stream-requeue-root-cause.md) | 2026-12-02 | `632d19e` | ریشهٔ احتمالی B6: `FileStreamLoadOperation.read()` بعد از cancel و در نبود داده دوباره `loadStreamFile()` را فراخوانی می‌کند؛ candidate fix نیازمند تست دستگاهی است | ۸ |
| [stage-35](stage-35-b12-b13-release-and-tag-integrity.md) | 2026-12-02 | `6d3ff87` / `0aa18c9` | هر دو ABI برای B12/B13 ساخته و امضا شدند؛ نسخه 13.4.0 و پکیج تأیید شد؛ خطای هدف تگ انتشار پیدا و `--target $GITHUB_SHA` اصلاح شد؛ ران اصلاحی در انتظار تأیید | ۲۳، ۲۴ |
| [stage-36](stage-36-b6-close-path-audit.md) | 2026-12-02 | `a9385f4` | ممیزی دقیق close/read race در B6: شرط حلقهٔ `read()` پس از `close()` هنوز می‌تواند به `loadStreamFile()` برسد؛ حذف listener به‌تنهایی cancel نمی‌کند؛ پچ بدون تست دستگاه اعمال نشد | ۸ |
| [stage-37](stage-37-xtel-31-corrective-release.md) | 2026-12-02 | `0aa18c9` | ران اصلاحی ۳/۳ موفق؛ تگ `xtel-31` دقیقاً به SHA سورس بیلد اشاره می‌کند؛ دو APK امضا و منتشر شدند؛ اندازه، نسخه و SHA-256 بررسی شد | ۲۳، ۲۴ |
| [stage-38](stage-38-b6-cancellation-integration-map.md) | 2026-12-02 | `9c6804e` | مسیر کامل لغو در ChatMessageCell تا DataSource/ExoPlayer ردیابی شد؛ cancel فعلی stream را علامت‌گذاری نمی‌کند؛ read می‌تواند عملیات مشترک را دوباره بسازد | ۸ |
| [stage-39](stage-39-b6-buffered-playback-cancel.md) | 2026-12-02 | `262f9f8` | تصمیم UX ثبت و پچ اولیه B6 اضافه شد؛ CI خطای escaping در exact-match patcher را پیش از اعمال سورس شناسایی کرد | ۸ |
| [stage-40](stage-40-b6-cancel-race-guard.md) | 2026-12-02 | `2484239` | قفل مشترک بین read و cancel طراحی شد تا race صف‌شدن مجدد loadStreamFile بسته شود؛ اعتبارسنجی به‌علت همان escaping معیوب متوقف ماند | ۸ |
| [stage-41](stage-41-b6-exact-match-patcher-fix.md) | 2026-12-02 | `428635a` | escaping رشته‌های patcher اصلاح شد؛ patch validation موفق شد و همهٔ پچ‌ها روی کلون تازه اعمال شدند؛ ۱۷ منبع XML اعتبارسنجی شد | ۸ |
| [stage-42](stage-42-b6-all-requeue-guards.md) | 2026-12-02 | `17da5e7` | تمام مسیرهای loadStreamFile در read و بازیابی فایل گمشده زیر قفل لغو قرار گرفتند؛ patch validation موفق و ZIP همگام شد (`9c8ebe0`) | ۸ |
| [stage-43](stage-43-b6-close-cancel-ordering.md) | 2026-12-02 | `5c5e108` | close ابتدا stream را زیر همان قفل read/cancel می‌بندد؛ CI یک exact-match با دو رخداد همسان را گزارش کرد | ۸ |
| [stage-44](stage-44-b6-duplicate-anchor-count.md) | 2026-12-02 | this commit | تعداد جایگزینی دو شرط یکسان بعد از latch صریحاً ۲ شد؛ هر دو مسیر close و cancel را پوشش می‌دهند | ۸ |
| [stage-19](stage-19-unified-bubble-width.md) | 2026-12-01 | `eee4f34` | تعمیر B5: یک منبع واحد عرض در `XtelFullWidth`، رفع بیرون‌زدگی متن/ریپلای، مدیا با نسبت واقعی و سقف ارتفاع، رفع شکست پچ روی master ۱۳.۴.۰، حذف کف ۱۶۰dp حباب (صفحهٔ تقسیم‌شده) + اسکریپت `tools/check_full_width.py` و رفع شکست بیلد روی AGP 9 (D10) | ۹ |

## وضعیت فعلی (آخرین به‌روزرسانی: 2026-12-03, stage-67)

- **بیلد `#28` سبز شد:** ران `46847338671` روی `bc2c4b2` هر سه job را **success** برد و
  ریلیز **`xtel-28`** منتشر شد (arm64: ۴۴٬۹۷۶٬۰۰۳ بایت، armv7: ۴۴٬۳۷۳٬۸۹۹ بایت).
- **stage-33 — ZIP قطعی و تکرارپذیر شد:** `make_zip.py` زمان/ویژگی‌های ثابت می‌نویسد؛ دو بار ساخت پیاپی در ران `46876313450` با `cmp` یکسان بود. آرشیو همگام در `c78dcb1` ثبت شده و اجرای بعدی نیز همان فایل را تأیید کرد.
- **stage-32 — `Xtel-patch.zip` در شاخه همگام شد:** ران `46875074702` بعد از بازسازی زیپ از `patch_files/`، اعمال پچ و اعتبارسنجی XML، آرشیو تازه را با کامیت `d2a3fec` به شاخه push کرد. مسیر push در صورت هم‌زمانی commitها، fetch/rebase و retry می‌کند.
- **stage-36 — ممیزی عمیق‌تر B6:** `FileStreamLoadOperation.read()` به‌علت شرط `(... && opened) || file == null` حتی بعد از `close()` ممکن است دوباره `loadStreamFile()` را صدا بزند؛ `removeStreamListener()` نیز فقط حذف listener را روی stageQueue صف می‌کند و لغو خودکارِ بدون listener در کد فعلی کامنت است. پچ هنوز اعمال نشده؛ تست دستگاهی و تصمیم UX لازم است.
- **stage-39 تا stage-44 — B6 رفتار و پچ:** کاربر انتخاب کرد که پخش تا پایان بافر موجود ادامه یابد. مرز بافر snapshot می‌شود و پس از آن EOF رخ می‌دهد؛ تمام مسیرهای درخواست مجدد زیر قفل لغو قرار گرفته‌اند و close پیش از آزادسازی فایل stream را غیرفعال می‌کند. Stage 42 validation سبز شد؛ stage-43 فقط به‌علت دو رخداد یکسان در exact-match متوقف شد؛ stage-44 تعداد مورد انتظار را ۲ می‌کند و validation/build تازه را اجرا می‌کند. تست دستگاهی همچنان لازم است؛ [stage-39](stage-39-b6-buffered-playback-cancel.md)، [stage-40](stage-40-b6-cancel-race-guard.md)، [stage-41](stage-41-b6-exact-match-patcher-fix.md)، [stage-42](stage-42-b6-all-requeue-guards.md)، [stage-43](stage-43-b6-close-cancel-ordering.md)، [stage-44](stage-44-b6-duplicate-anchor-count.md). پچ بدون این تصمیم اعمال نشد.
- **stage-37 — انتشار اصلاحی تأیید شد:** ران `46887316827` هر سه job را success برد. تگ `xtel-31` مستقیماً به SHA `0aa18c955dd774f7818239c99bbb2fa85bc98e68` (همان `head_sha` ران) اشاره می‌کند. هر دو APK با `zipalign` و `apksigner verify` موفق، پکیج `com.xtel.app` و نسخه `13.4.0`/کد `73719` منتشر شدند. SHA-256 و اندازهٔ فایل‌ها با نسخهٔ قبلی `xtel-30` یکسان است؛ این ران فقط اتصال صحیح تگ به سورس را اصلاح کرد. لینک‌ها در بخش دانلود زیر.
- **APKهای آمادهٔ نصب (xtel-31):** [arm64-v8a](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-31/Xtel-arm64-v8a.apk) · [armeabi-v7a](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-31/Xtel-armeabi-v7a.apk) · [صفحهٔ ریلیز](https://github.com/Sadra-ssj/Xtel/releases/tag/xtel-31).
- **APKهای آمادهٔ نصب (xtel-30):** [arm64-v8a](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-30/Xtel-arm64-v8a.apk) و [armeabi-v7a](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-30/Xtel-armeabi-v7a.apk). این دو فایل امضاشده و قابل نصب‌اند؛ تگ سورسشان در ران اصلاحی بعدی درست می‌شود.
- **stage-30 — B13 (مورد ۲۴) پیاده‌سازی شد:** تپ روی محدودهٔ آواتار در `DialogCell`، callback به `DialogsActivity` و منوی Share/Copy/Direct Share؛ منوی long-press دست‌نخورده است. پچ در CI اعمال و در هر دو ABI کامپایل شد؛ تست رفتار واقعی روی گوشی مانده.
- **stage-29 — B12 (مورد ۲۳) پیاده‌سازی اولیه شد:** سه آیکون Gold/Bronze/Purple در enum، رشته‌ها، aliasهای Manifest و منابع adaptive/legacy اضافه شدند؛ foreground اصلی Xtel ثابت است. CI و تست روی گوشی هنوز مانده.
- **stage-28 — ایمنی بستهٔ پچ:** ورک‌فلو اکنون قبل از هر بیلد، `Xtel-patch.zip` را از `patch_files/` بازسازی و صحت تطابق را بررسی می‌کند. ران جاری `46866735796` از کامیت قبلی شروع شده و این گام را اجرا نکرده است.
- **stage-34 — ریشهٔ بازصف‌بندی دانلود B6 مشخص‌تر شد:** `FileStreamLoadOperation.read()` وقتی دادهٔ بافرشده ندارد، دوباره `loadStreamFile()` را صدا می‌زند؛ پس cancel کردن عملیات در حالی که stream باز است می‌تواند با read بعدی دانلود را برگرداند. بستن player/stream قبل از cancel نامزد رفع است اما playback را هم متوقف می‌کند؛ تست دستگاهی هنوز لازم است.
- **stage-27 — B6 ممیزی شد:** مسیر اصلی لغو در `ChatMessageCell.didPressButton()` پرچم `loadingCancelled` را ثبت و `FileLoader.cancelLoadFile()` را فراخوانی می‌کند؛ اما `FileStreamLoadOperation.read()` در نبود داده دوباره `loadStreamFile()` را صدا می‌زند و می‌تواند دانلود را از نو صف کند. بستن stream قبل از cancel نامزد رفع است، ولی چون playback را متوقف می‌کند، بازتولید/تأیید دستگاهی لازم است؛ پچ حدسی اعمال نشد.
- **stage-26 — B10 (مورد ۶) بیلد سبز شد:** ران `46866735796` روی `391c1c4` هر سه job را **success** برد و ریلیز `xtel-29` با دو APK امضاشده منتشر شد (arm64: ۴۴٬۹۷۶٬۰۰۳ بایت، armv7: ۴۴٬۳۷۳٬۸۹۹ بایت). آیتم «Message details» در منوی پیام کانال از شمارنده‌های خود لیست استفاده می‌کند؛ تأیید بصری روی گوشی مانده.
- **stage-24 — بیلد `#27` قرمز شد و رفع شد:** ران `46836890889` روی `ac38139` در
  `compileReleaseJavaWithJavac` شکست؛ تنها خطا `ConnectionsManager` در `XtelGhostPreview` بود که در
  تلگرام ۱۳.۴.۰ به `org.telegram.tgnet` منتقل شده. ایمپورت اصلاح شد، بخش اسپن/ایمپورت‌های اضافی حذف و
  محاسبهٔ ستون‌های گرید ساده شد. `ALL PATCHES APPLIED`، `javalang` parse ok (شش فایل)، زیپ ۵۳ ورودی
  `up to date`؛ ران تازهٔ CI در انتظار است.
- **stage-23 — B9 (مورد ۵) پیاده شد:** `XtelGridView` (پروفایل مربعی، نام زیر تصویر، بج نخوانده)
  ردیف‌های خود لیست را می‌خواند تا دو چیدمان اختلاف نکنند؛ «Layout: grid/list» در منوی فولدر؛
  Ghost Mode با سوییچ در Xtel Settings و شیت `XtelGhostPreview` (تا ۲۰ پیام، بدون Seen، فقط روی بج
  نخوانده، Seen فقط با بازکردن چت)؛ نام فولدر در نوار بالا هنگام عوض‌کردن تب درست می‌شود
  (ریشهٔ باگ نام اشتباه)؛ Contacts/Calls/New Group از منوی سه‌نقطه حذف شدند.
  (`ALL PATCHES APPLIED`، `javalang` parse ok، زیپ ۵۳ ورودی `up to date`) — تأیید بصری مانده.
- **آخرین ریلیز:** `xtel-26` — ران `46768758411` روی `66db3f9` سبز (۳/۳)، با
  [Xtel-arm64-v8a.apk](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-26/Xtel-arm64-v8a.apk) و
  [Xtel-armeabi-v7a.apk](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-26/Xtel-armeabi-v7a.apk).

- **stage-22 — تب آیکونی نام را نگه می‌دارد:** `FilterTabsView.Tab.xtelIconOnly` + `getXtelTitleWidth()`؛
  `addTab` دوباره نام کامل را می‌گیرد و `setXtelFolderGlyph(...)` گلیف و عرض را با هم می‌گذارد؛ فقط رسم
  عنوان در حالت آیکونی حذف می‌شود. `ALL PATCHES APPLIED`، `javalang` parse ok، زیپ ۵۱ ورودی `up to date`
  ([stage-22](stage-22-icon-tabs-keep-name.md)).
- **آخرین ریلیز:** `xtel-25` — ران `46748377871` روی `9255022` سبز (۳/۳)، با
  [Xtel-arm64-v8a.apk](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-25/Xtel-arm64-v8a.apk) و
  [Xtel-armeabi-v7a.apk](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-25/Xtel-armeabi-v7a.apk).
- **بیلد سبز شد (stage-21):** ران `46748377871` روی `9255022` هر سه job را **success** برد و ریلیز `xtel-25`
  ساخته شد (arm64: ۴۴٬۹۷۶٬۲۸۸ بایت، armv7: ۴۴٬۳۷۴٬۱۸۴ بایت).

- ۸ مورد ✅، ۱ مورد ⛔، ۱۱ مورد 🟡، ۴ مورد ❌ (۲۴ سطر) — جزئیات در `CHECKLIST.md`.
- **بیلد سبز شد (stage-20b):** ران `46651460933` روی `f4864a4` هر سه job را **success** برد و ریلیز
  **`xtel-24`** ساخته شد (arm64: ۴۴٬۹۷۲٬۱۹۲ بایت، armv7: ۴۴٬۳۷۴٬۱۸۴ بایت). هفت فولدر آماده روی همین APK است.
- **stage-21 — B8 بخش ۲:** هر فولدر حالت مرتب‌سازی خودش را دارد: «More & Last Seen» (نخوانده‌ها اول، بیشترین
  نخوانده بالاتر، بعد تاریخ) یا «newest message» (رفتار تلگرام). ذخیره در `mainPreferences` با خط `id:mode:name`.
  لیست هنگام پیام تازه لنگر می‌شود (شناسه + آفست ردیف بالای صفحه برمی‌گردد) تا زیر انگشت جابه‌جا نشود. منوی فولدر
  «Sort» و «Mute for…» گرفت و نوار تب‌ها آیکونی شد: نام فولدر باز در نوار بالا نوشته می‌شود و عنوان Xtel روی
  «All chats» برمی‌گردد (کلید `xtel_folder_icon_tabs`، پیش‌فرض روشن). منوی فولدر هم کلید «Show folder names» دارد.
- **ماندهٔ B8:** فقط تأیید بصری روی APK تازه (گلیف تب، خواندن نام با TalkBack، نام فولدر باز در نوار بالا،
  و برگشت با خاموش‌کردن کلید «Show only folder icons»)، به‌علاوهٔ محدودیت بج نخواندهٔ فولدرهای باریک‌شده (شمارندهٔ سرور).
- **آیتم بعدی صف:** B9 (مورد ۵) — List/Grid + Ghost Mode.
- **بیلد سبز شد (stage 19b):** ران `46584445619` روی `eee4f34` هر سه job را **success** برد و ریلیز
  **`xtel-23`** ساخته شد (arm64: ۴۴٬۹۷۲٬۱۹۲ بایت، armv7: ۴۴٬۳۷۰٬۰۸۸ بایت). گام تازهٔ `sed` برای حذف
  گزینهٔ حذف‌شدهٔ AGP 9 کار کرد؛ پس B5 روی APK تازه قابل تأیید بصری است.
- **stage-20 — B8 بخش ۱:** هفت فولدر آماده در صفحهٔ Folders با یک تپ ساخته می‌شوند
  (`XtelChatFolders` + سکشن تازه در `FiltersSetupActivity`). چهارتا فیلتر خالص سروری‌اند؛
  Supergroups/Favourites/Owner روی دستگاه باریک می‌شوند، چون پرچم‌های فیلتر تلگرام فقط
  users/groups/channels/bots را می‌شناسند. نقطهٔ اعمال: `DialogFilter.includesDialog` که همهٔ
  مسیرهای عضویت از آن می‌گذرند. بخش دوم B8 (Sort «More & Last Seen» + پرش لیست) مانده.
- **تأییدنشده (بصری):** هفت ردیف فولدر و محتوای هرکدام؛ به‌علاوهٔ همهٔ موارد قبلی (رنگ‌ها، اسپلش،
  هدر کشو، عرض حباب‌ها).
- **stage-19 — تعمیر B5:** عرض حباب/متن/مدیا همه از `XtelFullWidth` می‌آید (`insetDp`، `bubbleWidth`،
  `backgroundWidth`، `textWidth`). ریشهٔ بیرون‌زدگی متن و ریپلای: متن ۳۰dp پهن‌تر از حباب چیده می‌شد؛
  عکس‌ها هم با هک `photoHeight = photoWidth*2` کشیده می‌شدند. هر دو حذف شد. همچنان تأییدنشدهٔ بصری.
- **stage-19 — ران `46559949545` شکست خورد، ولی نه از کد ما:** گام اعمال پچ **success** بود و بیلد در ۱m۱۲s
  روی `android.defaults.buildfeatures.buildconfig` (حذف‌شده در AGP 9) مُرد، چون Telegram `378037ad` (۱۳.۴.۰)
  یک ساعت قبل AGP را به 9.5.2 برده بود. گام `sed` در ورک‌فلو اضافه شد (**D10**) و مارکر `stage 19b` بامپ شد.
  ریلیز تازه‌ای ساخته نشد؛ `releases/latest` هنوز `xtel-21` است.
- **stage-19 — بررسی عرض با اسکریپت:** `tools/check_full_width.py` (عددها از خود `XtelFullWidth.java`) اول
  **۵ از ۲۵** مورد را رد کرد: کف `MIN_BUBBLE_DP=160` در صفحهٔ تقسیم‌شده بر عرض ردیف پیروز می‌شد و حباب را
  تا ۱۵۳px و متن را تا ۱۸۹px بیرون می‌زد. کف حباب و کف ۶۰dp متن حذف شدند (ردیف همیشه سقف است) و اجرای
  دوم **۲۵/۲۵ سبز** شد: ۳۶۰/۴۱۲/۴۸۰dp و حالت تقسیم‌شده، متن همیشه ۲۲dp باریک‌تر از حباب (**D11**).
- **stage-18 — B5 پیاده شد:** `XtelFullWidth` (کلید `xtel_full_width`، پیش‌فرض خاموش)، سوییچ واقعی در
  Xtel Settings، و یک عرض حباب برای همهٔ انواع پیام. آلبوم/ویدئوی گرد/استیکر استثنا هستند.
  بیلد `46529500851` هر دو APK را ساخت و امضا کرد ولی گام `Create GitHub Release` خطا داد؛ ریلیز تازه‌ای
  منتشر نشد (آخرین ریلیز `xtel-21`).
- مرحلهٔ بعد: `reports/BACKLOG.md` → B8 (فولدرها/Sort — شامل مورد ۲۲)، B9، B10، B6، بعد B12 (آیکون‌ها) و B13 (منوی آواتار).
- **stage-17 — ریشهٔ گزارش تازهٔ کاربر:** `Xtel-patch.zip` از ۲۹-۱۱ به‌روز نشده بود (`grep xtelPinkifyBlueAccents` → ۰)، پس APK منتشرشده پچ‌های مرحلهٔ ۱۲ (R1/R2/D5/D7) را **نداشت**. آن پنج مورد «تأییدنشده» در واقع در بیلد نبودند. زیپ بازسازی شد (۴۹ ورودی) و `make_zip.py --check` سبز است؛ از این پس هر مرحله با `python3 patch_files/make_zip.py` بسته می‌شود.
- **اسپلش (مورد ۲۱):** `drawable/xtel_splash_320.xml` (دایرهٔ صورتی + هواپیمای سفید) در هر دو استایل اسپلش وصل شد.
- **صف قفل‌شده:** B5 ✅ (stage-18) → **B8 بعدی** → B9 → B10 → B6؛ سپس B12 (مورد ۲۳) و B13 (مورد ۲۴).
- stage-12: R1 و R2 کامل شدند (ریاضی اسکرول تمام؛ آبی باقی‌ماندهٔ جدول رنگ با `Theme.xtelPinkifyBlueAccents` صورتی می‌شود) و ایرادهای نوار بالا (گلیف سفید/بی‌حرکت، نبود سپر، دکمهٔ منو در راست، نبود عکس پروفایل در کشو) برطرف شد.
- **بیلد سبز است (stage-16):** ران `46407008695` روی `76c531d` → **success**، هر سه job سبز؛
  ریلیز `xtel-18` با `Xtel-arm64-v8a.apk` (۴۲٬۴۸۸٬۲۹۸ بایت) و `Xtel-armeabi-v7a.apk` (۴۱٬۲۱۰٬۳۵۴ بایت).
  علت توقف قبلی: مخزن خصوصی + تمام‌شدن سهمیهٔ رایگان Actions؛ با public شدن مخزن رفع شد.
  کاربر APK را نصب کرده و وارد شده است. جزئیات: [reports/stage-16-ci-run-green.md](stage-16-ci-run-green.md).
- **تأییدنشده (بصری):** رنگ نقطه‌های وضعیت/سپر، صورتی‌شدن کامل تم و دیالوگ‌ها، جای دکمهٔ منو در چپ،
  هدر پروفایل در کشو، و نبود فضای خالی کادر سرچ — تا اسکرین‌شات یا گزارش کاربر باز است.
- گزارش `Xtel_Report_Issues.pdf` رسید و بندهایش با شمارهٔ ۲۰ تا ۲۴ ثبت شدند
  ([stage-17](stage-17-splash-and-zip-sync.md)).
- بیلد: `Xtel-patch.zip` همگام با `patch_files/`؛ پچ روی کلون تازهٔ `DrKLO/Telegram` (master `5fc363d`) تا `ALL PATCHES APPLIED` می‌رود.
  کامپایل جاوا و لینک منابع در این محیط با نصب دستی JDK/SDK در `/tmp` ممکن است؛ ساخت APK (نیتیو/امضا) نه.
- **بیلد stage-09 روی Actions سالم ساخته شد** (۲ job از ۲، ۲h04m54s، ۴ artifact)؛ تنها job `Publish to Releases` به‌خاطر محدودیت پرداخت/سقف هزینهٔ GitHub اجرا نشد. جزئیات: [reports/build-error-triage.md](build-error-triage.md).
- متن کامل `Xtel_Requirements.pdf` در `docs/Xtel_Requirements.txt` ذخیره شد (دائمی، داخل مخزن)؛ جزئیات موارد ۴، ۵، ۶، ۸، ۹ در `BACKLOG.md` تأیید شد.
- **صف کار قفل شد:** B5 → B8 → B9 → B10 → B6. هر درخواست تازه = مورد ۱۹ به بعد، بدون دست‌زدن به ۱–۱۸.
- ایرادهای گزارش‌شدهٔ کاربر روی کارهای انجام‌شده در `reports/DEFECTS.md` (D1–D6) ثبت شد؛ R1 (D1) اعمال شد و R2 (D2) در نوبت است.
- شمارش فعلی: ۵ ✅، ۱ ⛔، ۸ 🟡، ۴ ❌ (مورد ۲ و ۱۳ به‌خاطر ایرادهای D2/D1 از ✅ به 🟡 برگشتند).
