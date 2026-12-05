# Xtel — گزارش پیشرفت کار

این پوشه حافظهٔ پروژه است: هر مرحله یک فایل `stage-NN-*.md` دارد و این فایل فهرست آن‌هاست.
هدف: هیچ مرحله‌ای به‌خاطر چک‌لیست‌نشدن یا ثبت‌نشدن، فراموش یا نادیده گرفته نشود.

## پروتکل (برای هر جلسهٔ کاری)

**قبل از شروع:**
1. همین فایل را بخوان و آخرین مرحله را ببین.
2. `reports/BACKLOG.md` را بخوان (کار باقی‌ماندهٔ مرتب).
3. `CHECKLIST.md` را بخوان (۱۸ مورد اصلی + وضعیت).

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

| مرحله | تاریخ | کامیت | کار انجام‌شده | موارد چک‌لیست |
|-------|-------|-------|----------------|----------------|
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
| [stage-19](stage-19-unified-bubble-width.md) | 2026-12-01 | `eee4f34` | تعمیر B5: یک منبع واحد عرض در `XtelFullWidth`، رفع بیرون‌زدگی متن/ریپلای، مدیا با نسبت واقعی و سقف ارتفاع، رفع شکست پچ روی master ۱۳.۴.۰، حذف کف ۱۶۰dp حباب (صفحهٔ تقسیم‌شده) + اسکریپت `tools/check_full_width.py` و رفع شکست بیلد روی AGP 9 (D10) | ۹ |
| [stage-27](stage-27-pdf20-audit-and-replan.md) | 2026-12-03 | `c843fe6` | فاز صفر PDF تازه: استخراج و بازگردانی ۲۰ مورد (لایهٔ متنی برعکس)، ممیزی ۳۱ بند پچ و ریلیز `xtel-28`، بازنویسی کامل `CHECKLIST.md` و `reports/BACKLOG.md` به ۲۰ سطر، صف تازه | ۱–۲۰ |
| [stage-28](stage-28-search-button-and-item-map.md) | 2026-12-03 | کامیت جاری | تطبیق ۲۰ سطر با متن خوانای کاربر (`docs/Xtel_new_patch_20_items.txt`)، اصلاح سطر ۱۸ (نوار فرمت‌بندی متن، نه منوی آواتار) و سطر ۱۹، رفع باگ مورد ۱۱ (کادر سرچ روی سه‌خط) با بند ۳۲ | ۸، ۱۱، ۱۸، ۱۹ |
| [stage-30](stage-30-build-fix-and-release-assets.md) | 2026-12-03 | کامیت جاری | رفع شکست بیلد `47148495069`: `CubicBezierInterpolator.EASE_OUT_QUAD` در ۱۳.۴.۳ وجود ندارد → `EASE_OUT_QUINT` (بند ۳۲ / D12)؛ و از این پس هر ریلیز `xtel-NN` علاوه بر دو APK، `Xtel-patch.zip` و `xtel-release.yml` را هم به‌عنوان asset دارد | — (بلوکه‌کنندهٔ بیلد؛ ردیف ۱ صف دست‌نخورده) |
| [stage-31](stage-31-main-chats-topbar-strip-order.md) | 2026-12-03 | کامیت جاری | صفحهٔ اصلی چت‌ها، بخش ۱: نوار بالا (گلیف روح + دو ردیف سوییچ Proxy و Ghost Mode)، نوار فولدرها (۴۴dp، گلیف ۲۰dp، پدینگ ۱۰dp، فاصله ۶dp، نام ۱۳sp، خط ۳dp زیر فولدر انتخاب‌شده، فولدر فقط-آیکون ۴۴dp، نام فولدر باز کنار نام برنامه)، ترتیب «پربازدید و آخرین بازدید» با شمارش per-account که فقط با باز کردن چت بالا می‌رود و با حذف چت پاک می‌شود، و حذف sort قبلی از `XtelChatFolders` | ۳، ۱۰، ۱۳ |
| [stage-32](stage-32-ci-ndk-install-fix.md) | 2026-12-04 | کامیت جاری | رفع شکست بیلد `47227691142`: تلگرام ۱۳.۴.۳ ماژول `media:lib-effect-ndk` را با NDK **۲۸.۲.۱۳۶۷۶۳۵۸** بیلد می‌کند ولی ورک‌فلو فقط ۲۷ را نصب (و بقیه را پاک) می‌کرد؛ AGP در حین configure دانلود ناقص کرد (`Error reading Zip content from a SeekableByteChannel`) → NDK دوم در env، نگه‌داشتن هر دو نسخه، و گام نصب با ۳ تلاش + پاک‌کردن پکیج نیمه‌کاره | — (بلوکه‌کنندهٔ بیلد؛ ردیف ۱ صف دست‌نخورده) |
| [stage-29](stage-29-item-19-recent-actions-add-members.md) | 2026-12-03 | کامیت جاری | مورد ۱۹ (بخش ۱): «Recent Actions» (فقط سازنده/ادمین کانال یا گیگاگروپ) و «Add Members» (`canAddUsers`) در منوی سه‌نقطهٔ هدر چت با بند ۳۳، از همان مسیرهای `ChannelAdminLogActivity` و `GroupCreateActivity`+`addUsersToChat`؛ سه اکشن دیگر مانده | ۱۹ |
| [stage-35](stage-35-lambda-capture-fix.md) | 2026-12-04 | `c7e62c5` | رفع شکست ران `47369583472` روی `10994a9` (هر دو ABI): `XtelChatsScreen.java:337/340` — لامبدا در `order()` متغیر حلقه `mostRecentUnpinnedId` را می‌خواند که effectively final نیست → کپی `final` پیش از `Collections.sort`؛ **ران `47398321162` success و ریلیز `xtel-53`** | ۴، ۱۷ (partial) |
| [stage-36](stage-36-xtel-list-style.md) | 2026-12-04 | کامیت جاری | اولویت صفر بخش ۲: سبک لیست Xtel در `DialogCell` — بدون پیام آخر، عنوان وسط ردیف، ساعت/تیک/بج تلگرام حفظ با ۲۸dp جابهجایی به داخل، چشم ۲۰dp جدا با پیش‌نمایش ۵ پیام (`xtelHitPreview` + `LIST_PREVIEW_MESSAGES`) | ۴، ۱۷ (partial — منتظر ران) |

| [stage-38](stage-38-owner-review-fixes.md) | 2026-12-05 | کامیت جاری | هشت ایراد بازبینی مالک روی `xtel-55`: کرش منوی سه‌نقطه (`ItemOptions.getLinearLayout()` نال بود → `io.addView`)، هم‌خط شدن سه‌خط با ذره‌بین/سه‌نقطه و شروع عنوان از ۶۴dp، برگشت خط جداکننده و ردیف یک‌خطی (ساعت هم‌خط عنوان، بج زیر ساعت، حذف پیل «Open» ربات و نماد ویدئو کنار آواتار)، چشم نازک ۲۰dp با لمس ۳۰dp، بازطراحی پنجرهٔ پیش‌نمایش، گلیف روح (intrinsic ۲۰dp + دیسک صورتی) ۹۶dp از راست، نوار فولدر ۴۰dp/۳۶dp با نقطهٔ شمارنده، پنهان‌شدن سه‌خط هنگام جست‌وجو از `showSearch` | ۴، ۸، ۱۰، ۱۱، ۱۳، ۱۷ (partial) |
| [stage-40](stage-40-stories-title-folders-open.md) | 2026-12-05 | کامیت جاری | بازبینی جدید: stories عنوان Xtel را نگه می‌دارد، نام فولدر/Ghost با stories همگام، عرض فولدر ۳۲dp، شمارندهٔ کوچک زیر گلیف، دکمهٔ Open کوچک/مینیمال | ۴، ۱۰، ۱۳ (partial) |
| [stage-39](stage-39-open-button-ghost-migration.md) | 2026-12-05 | کامیت جاری | پاسخ بازبینی: دکمهٔ «Open» ربات حذف نشد، کوچک/مینیمال و به چپ چشم جابه‌جا شد؛ مهاجرت Ghost Mode به `XtelSettings` با fallback کلید قدیمی و gate خواندن؛ نماد Ghost قابل toggle (چشم صورتی/مشکی) و مخفی‌سازی کامل از نوار بالا از Xtel Settings/منوی سه‌نقطه | ۴، ۱۰ (partial) |

## وضعیت فعلی (آخرین به‌روزرسانی: 2026-12-05, stage-38 — سبز)

- **ریلیز `xtel-56`:** ران `47458121089` روی `d10149c` هر سه job را **success** برد و ریلیز با چهار
  asset منتشر شد. `sha256` فایل arm64 با `xtel-55` متفاوت است، پس assetها بیلد تازه‌اند.
  هشت ایراد بازبینی روی همین APK هستند؛ تأیید بصری مالک: `not run` (سقف ادعا `build verified`).

- **stage-38 — هشت ایراد بازبینی مالک روی `xtel-55` پیاده شد** ([گزارش](stage-38-owner-review-fixes.md)):
  کرش منوی سه‌نقطه، خط نوار بالا و شروع عنوان، جداکنندهٔ لیست و ردیف یک‌خطی، حذف پیل «Open» و
  نماد مدیای آواتار، بازطراحی چشم/پیش‌نمایش، گلیف روح، نوار فولدر جمع‌وجور و پنهان‌شدن دکمهٔ
  سه‌خط در حالت جست‌وجو. بررسی: `ALL PATCHES APPLIED` روی کلون `ac44f6f`، `javalang` ok روی هشت
  فایل، زیپ ۶۰ ورودی `up to date`، مارکر `stage 38`. **کامپایل اندروید در این محیط ممکن نیست؛
  نتیجهٔ واقعی فقط از ران Actions می‌آید. تأیید بصری مالک: `not run`؛ سقف ادعا `build verified`.**

## وضعیت فعلی (آخرین به‌روزرسانی: 2026-12-04, stage-36 — منسوخ با stage-38)

- **ریلیز `xtel-54`:** ران `47411901500` روی `e823b1f` هر سه job را **success** برد (هر دو ABI +
  publish) و ریلیز با چهار asset منتشر شد. سبک لیست Xtel (بدون پیام آخر، عنوان وسط، چشم ۲۰dp با
  پیش‌نمایش ۵ پیام) روی همین بیلد است. تأیید بصری مالک: `not run`.
- **v2:** طبق دستورالعمل تازه، شروع نیاز به مخزن `Sadra-ssj/Xtel-v2` و سه secret امضاست؛ این محیط
  ابزار ساخت مخزن/secret ندارد (`gh` نیست، توکن GitHub نیست، API = 401). جزئیات در
  [v2-blocker-and-brand](v2-blocker-and-brand.md)؛ رنگ برند اندازه‌گیری‌شده: `#EA1E77`.


- **بیلد سبز شد:** ران `47398321162` روی `c7e62c5` هر سه job را **success** برد و ریلیز
  **`xtel-53`** با چهار asset منتشر شد (`Xtel-arm64-v8a.apk`، `Xtel-armeabi-v7a.apk`،
  `Xtel-patch.zip`، `xtel-release.yml`). خطای effectively-final رفع شد و خطای دیگری نبود.
- **stage-36 — سبک لیست Xtel (اولویت صفر، بخش ۲):** ردیف‌های لیست حالا بدون پیام آخرند
  (`messageLayout`/`messageNameLayout` در سبک لیست کشیده نمی‌شوند)، عنوان وسط ارتفاع ردیف است،
  ساعت و تیک و بج نخواندهٔ تلگرام دست‌نخورده‌اند (فقط ۲۸dp به داخل رفته‌اند تا نوار ۲۰dp
  انتهای ردیف مال چشم باشد) و یک چشم ۲۰dp جدا با پیش‌نمایش ۵ پیام دارد که با `xtelHitPreview`
  تشخیص داده می‌شود و چت را باز نمی‌کند. پیش‌نمایش فقط از کش می‌خواند (بدون Seen/unread).
  بررسی: `ALL PATCHES APPLIED` روی کلون `ac44f6f`، `javalang` ok؛ **ران تازه در جریان است؛
  تأیید بصری مالک: `not run`**.

## وضعیت فعلی (آخرین به‌روزرسانی: 2026-12-04, stage-35)

- **stage-35 — رفع شکست ران `47369583472`:** آخرین ران ناموفق روی `10994a9de40c5cd7f39d3fe9d809aecf487df464`
  بود (نه `47301253730` که در سند قبلی ثبت شده بود؛ ران‌های `47301050709` و `47301253730` هم شکست
  خوردند). خطای واقعی از لاگ همان ران: `XtelChatsScreen.java:337` و `:340` —
  «local variables referenced from a lambda expression must be final or effectively final». ریشه:
  `mostRecentUnpinnedId` داخل حلقهٔ `order()` مقدار می‌گرفت و لامبدای `Collections.sort` آن را می‌خواند.
  رفع: کپی `final long recentUnpinnedId` پیش از sort و استفاده در همان دو خط؛ ترتیب لیست دست
  نخورد. بررسی: کلون دقیقاً روی کامیت قفل‌شدهٔ ورک‌فلو (`ac44f6f`) + `ALL PATCHES APPLIED`،
  `javalang` ok، زیپ ۵۶ ورودی `up to date`. **کامپایل اندروید در این محیط ممکن نیست؛
  نتیجهٔ واقعی فقط از ران Actions می‌آید.** موارد ۴/۱۷: `partial`، تأیید بصری مالک: `not run`.

## وضعیت فعلی (آخرین به‌روزرسانی: 2026-12-03, stage-31)

- **بیلد `#45` سبز شد:** ران `47172340013` روی `92c8a52` **success** و ریلیز **`xtel-45`** با هر چهار
  asset منتشر شد — `Xtel-arm64-v8a.apk`، `Xtel-armeabi-v7a.apk`، `Xtel-patch.zip` و
  `xtel-release.yml`؛ ران بعدی `47216445552` روی کامیت خودکار CI (`80bb8fc`) **cancelled** شد و کد
  تازه‌ای نداشت.

- **stage-31 — صفحهٔ اصلی چت‌ها، بخش ۱ (موارد ۳، ۱۰، ۱۳):** عددهای نوار بالا و نوار فولدرها یک‌جا در
  `XtelChatsScreen` هستند (نوار ۵۶dp، آیکون ۲۴dp با مرکز ۲۸dp، نام ۱۶dp بعد از سه‌خط و ۲۰sp، گلیف روح
  ۲۰dp و ۲۰۰ms؛ نوار فولدر ۴۴dp، گلیف ۲۰dp، پدینگ ۱۰dp، فاصله ۶dp، نام ۱۳sp، خط انتخاب ۳dp، فولدر
  فقط-آیکون ۴۴dp). گلیف روح با `XtelGhostGlyph` کنار ذره‌بین آمد و منوی سه‌نقطه دو ردیف سوییچ گرفت:
  Proxy و Ghost Mode (بدون صفحهٔ تازه، یک مقدار مشترک با Xtel Settings). نام فولدر باز کنار نام Xtel در
  نوار بالا نوشته می‌شود (۸dp، ۱۱sp، رنگ ثانویه، هم‌خط) نه جای آن. ترتیب «پربازدید و آخرین بازدید» از
  شمارش per-account می‌آید که فقط با باز کردن چت بالا می‌رود و با حذف چت پاک می‌شود؛ sort قبلی از
  `XtelChatFolders` حذف شد تا فقط یک پیاده‌سازی بماند. بررسی: `ALL PATCHES APPLIED` (۳۴ بند)،
  `javalang` ok (MessagesController در خود تلگرام هم پارس نمی‌شود؛ محدودیت پارسر)، هیچ `XtelChatFolders.SORT_`
  نمانده، `XtelGhostPreview` بدون read/readHistory، زیپ ۵۵ ورودی `up to date`، مارکر `stage 31`.
  **بخش ۲ همین صفحه (موارد ۴ و ۱۷: لیست، گرید، پیش‌نمایش) در صف است و تأیید بصری روی APK تازه مانده.**


- **stage-30 — رفع شکست بیلد + assetهای ریلیز:** لاگ `ci/gradle-arm64-v8a.tail.log` ریشه را نشان داد:
  `DialogsActivity.java:3102: cannot find symbol — CubicBezierInterpolator.EASE_OUT_QUAD`؛ آن ثابت در
  ۱۳.۴.۳ وجود ندارد و همان کد stage-28 (بند ۳۲، مورد ۱۱) بود که `javalang` نمی‌توانست ببیند (D12).
  به `EASE_OUT_QUINT` تغییر کرد (همان ثابتی که خود `DialogsActivity` استفاده می‌کند). جدا از آن،
  job `publish` ورک‌فلو حالا `actions/checkout` دارد و `gh release create` علاوه بر APKها،
  `Xtel-patch.zip` و `.github/workflows/xtel-release.yml` را هم آپلود می‌کند؛ پس لینک دائمی
  `releases/download/xtel-NN/...` برای پچ و ورک‌فلو هم وجود دارد. بررسی: `ALL PATCHES APPLIED`
  (۳۳ بند روی کلون `ac44f6f`)، `javalang` سالم روی `DialogsActivity`/`ChatActivity`، نمادها و
  ریسورس‌های تازه در سورس واقعی چک شدند، زیپ `up to date` (۵۳ ورودی)، مارکر `stage 30`.
  **بیلد تازه پس از پوش همین کامیت خودکار شروع می‌شود؛ نتیجه و لینک ریلیز در مرحلهٔ بعد ثبت می‌شود.**
 
- **stage-29 — مورد ۱۹ (بخش ۱):** دو گزینهٔ «Recent Actions» و «Add Members» به سه‌نقطهٔ هدر
  صفحهٔ چت وصل شدند (بند ۳۳، فقط `ChatActivity.java`): Recent Actions برای کانال/گیگاگروپ
  وقتی `currentChat.creator` یا `ChatObject.hasAdminRights` باشد و با همان
  `ChannelAdminLogActivity`؛ Add Members با شرط خود تلگرام `ChatObject.canAddUsers` و همان بلوک
  `GroupCreateActivity` + `addUsersToChat` که در `ProfileActivity.openAddMember` بود (چت بعد از
  افزودن، `loadFullChat` می‌زند). سه گزینهٔ دیگر این مورد (Add to Favorites، Add to Folder،
  Go to first message) در ۱۳.۴.۳ وجود ندارند و باید ساخته شوند؛ مرحلهٔ بعد همان است.
  **کامپایل اندروید در این محیط ممکن نیست**؛ بررسی: `ALL PATCHES APPLIED` (۳۳ بند)، پارس
  `javalang` سالم، زیپ `up to date` (۵۳ ورودی). مارکر ورک‌فلو به `stage 29` رسید، پس بیلد با پوش
  همین کامیت شروع می‌شود و نتیجه‌اش در مرحلهٔ بعد ثبت می‌شود (بیلد ~۱ ساعت است).

- **stage-28 — تطبیق سطرها با متن خوانا + رفع باگ سه‌خط:** متن خوانای ۲۰ مورد از پیام کاربر
  در `docs/Xtel_new_patch_20_items.txt` ذخیره شد (دیگر وابسته به لایهٔ برعکس PDF نیستیم) و هر
  ۲۰ سطر با آن تطبیق داده شد. دو تلاقی غلط پیدا و اصلاح شد: سطر ۱۸ «نوار ابزار فرمت‌بندی متن»
  است (نه منوی آواتار — که از لیست ۲۴ سطری قدیمی آمده بود و **هیچ پچی هم نداشت**) و سطر ۱۹
  همان گزینه‌های سه‌نقطهٔ صفحهٔ چت است. مورد ۱۱ (کادر سرچ روی سه‌خط سمت چپ) در بند ۳۲ رفع شد:
  دکمهٔ سه‌خط حالا فیلد `xtelMenuButton` است و در `onSearchFieldVisibilityChanged` با انیمیشن
  ۱۸۰ms محو/کوچک می‌شود و با بستن جست‌وجو برمی‌گردد؛ در حالت جست‌وجو لمس هم نمی‌گیرد.
  نوار فرمت‌بندی (مورد ۱۸) از خود تلگرام ۱۳.۴.۳ هست، پس پچ لازم ندارد. صف تازه: مورد ۱۹ →
  مورد ۱ → تکمیل UI → ۵ → ۶ → طراحی → نگهداری.

- **stage-27 — فاز صفر PDF تازه (۲۰ مورد):** پیوست `Xtel new patch.pdf` منبع حقیقت شد.
  لایهٔ متنی‌اش با حروف presentation-form و برعکس ذخیره شده بود؛ ۲۰ مورد استخراج و بازگردانی شد
  و شاهد متنی هر سطر در گزارش آمده. مخزن (۳۱ بند پچ + ریلیز `xtel-28`) ممیزی شد و
  `CHECKLIST.md` و `reports/BACKLOG.md` از ۲۴ سطر به ۲۰ سطر بازنویسی شدند؛ صف تازه:
  مورد ۸ → ۱۸ → ۱ → ۱۹ → تکمیل UI → نگهداری. `patch_files/` دست‌نخورده است.

- **بیلد `#28` سبز شد:** ران `46847338671` روی `bc2c4b2` هر سه job را **success** برد و
  ریلیز **`xtel-28`** منتشر شد (arm64: ۴۴٬۹۷۶٬۰۰۳ بایت، armv7: ۴۴٬۳۷۳٬۸۹۹ بایت).
- **stage-26 — B10 (مورد ۶) پیاده شد:** آیتم «Message details» در منوی هر پیام کانال
  (`OPTION_XTEL_MESSAGE_DETAILS = 120`)، دیالوگ Views/Forwards/Comments از شمارنده‌های
  خود لیست؛ تلگرام فقط آمار ادمین دارد پس تکرار نیست. بیلد آن در انتظار است.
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
- **stage-33:** شکست کامپایل ران `47237371210` رفع شد — گام NDK (stage-32) درست کار کرد و خطاها ۲۴ «cannot find symbol» بود: چهار ارجاع کوتاه `XtelChatsScreen` در `DialogsActivity` بدون import، و API حذف‌شدهٔ `XtelChatFolders` (`iconTabs`/`layoutMode`/`LAYOUT_*`/`ghostMode`) که stage-31 در بازنویسی فایل گم کرده بود. API در `XtelChatFolders` بازگردانده شد و مرتب‌سازی تک‌نسخه در `XtelChatsScreen` ماند؛ `ALL PATCHES APPLIED` + بررسی نمادها + زیپ همگام. گزارش: [stage-33](stage-33-compile-symbol-fix.md)؛ ران تازه `47246722308` روی کامیت `eea2f2a` در حال اجراست.


## ۲۰۲۶-۱۲-۰۴ — Priority Zero / تصحیح وضعیت واقعی و قفل دامنه

- آخرین ریلیز موفق: `xtel-49`؛ ران `47246722308`؛ کامیت `eea2f2a14e6c3a7455484be57a9288fe7ca3843c`.
- آخرین ران ناموفق: `47301253730`؛ کامیت `c115f748404b5a05d9d4db339079f342ead7019e`؛ هر دو ABI (`arm64-v8a` و `armeabi-v7a`) شکست خوردند.
- لاگ کامل همان دو job خطای واقعی را نشان می‌دهد: (۱) `ChatActivity.java:3960` متد `createSimpleBulletin(int,String)` در آن scope وجود ندارد؛ (۲) `XtelGridView.java:97` به‌علت import/مرجع حل‌نشدهٔ `XtelChatFolders` کامپایل نمی‌شود. کمبود حافظه/فضای دیسک علت نیست؛ گزارش runner حدود ۱۴GiB حافظهٔ در دسترس و ۸۶GiB فضای خالی نشان می‌دهد.
- اقدام بعدی محدود به رفع این دو خطای تشخیص‌داده‌شده، سپس ممیزی و اصلاح فقط PDF موارد ۴ و ۱۷ است.
- PDF مورد ۱۹ و همهٔ حوزه‌های خارج از Priority Zero قفل و شروع‌نشده باقی می‌مانند.
- موارد ۴/۱۷ هنوز `partial` هستند؛ build سبز و نصب/تأیید بصری مالک هنوز رخ نداده است. بنابراین `awaiting owner visual approval` هنوز قابل ثبت نیست.

## ۲۰۲۶-۱۲-۰۴ — stage-37: ادغام دستورالعمل v2 در همین فورک

- **تصمیم:** مخزن `Sadra-ssj/Xtel` می‌ماند؛ ساخت `Xtel-v2` از این محیط شدنی نیست و در
  [v2-blocker-and-brand.md](v2-blocker-and-brand.md) مستند است. دیسیپلین v2 در همین مخزن اجرا شد.
- **سند واحد فرمان:** [docs/XTEL_MASTER_SPEC.md](../docs/XTEL_MASTER_SPEC.md) — PDF ۲۰ موردی +
  میلمایل‌های M0…M8، صف واحد، دروازه‌های کیفیت، مرزهای محیط.
- **بنیان `com.xtel.*` در بیلد:** `XtelSettings`، `XtelEvents`، `XtelDimens`، `XtelReadGuard` با
  بند `B9b` پچ به `TMessagesProj/src/main/java/com/xtel/` کپی می‌شوند.
- **نگهبان خواندن وصل شد:** `XtelGhostPreview.showPreview` → `enterPreview()` و
  `setOnDismissListener` → `exitPreview()` با شمارندهٔ تودرتو.
- **بررسی‌ها:** `ALL PATCHES APPLIED` روی کلون تازهٔ `ac44f6f…` · `javalang` ok روی ۴ فایل
  `com.xtel.*` و `XtelGhostPreview` · زیپ `60 entries` و `up to date`.
- **اجرا نشده:** کامپایل اندروید (SDK/NDK نیست)، اجرا روی دستگاه، تأیید بصری مالک.
- **عمداً دست‌نخورده:** مهاجرت Ghost به `XtelSettings` (مرحلهٔ بعد، با fallback کلید قدیمی)،
  gate کردن مسیرهای read، و مورد ۱۹.

### نتیجهٔ stage-37

- ران `47433120502` روی `254e909`: **success** (هر سه job) → ریلیز **`xtel-55`** با چهار asset.
- `com.xtel.*` در APK کامپایل شد؛ `XtelReadGuard` روی مسیر پیش‌نمایش وصل است.
- `docs/XTEL_MASTER_SPEC.md` سند واحد فرمان شد (PDF ۲۰ موردی + v2 در یک صف).
- مرحلهٔ بعد: مهاجرت Ghost به `XtelSettings` با fallback کلید قدیمی، سپس مورد ۱ یا مورد ۱۹.
