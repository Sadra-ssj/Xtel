# stage-59 — رفع Grid top inset (PDF-17)

- تاریخ: 2026-12-03
- شاخه: feature/b8-chat-folders-sort
- وضعیت: پچ آمادهٔ validation.

## مرحلهٔ ۱ — تحلیل عمیق
- PDF-17 می‌گوید در حالت Grid، ردیف کانال‌ها/چت‌ها زیر نوار بالایی قرار می‌گیرد و بخشی از کنترل‌های بالا را می‌پوشاند.
- DialogsRecyclerView در onMeasure مقدار top padding را بر اساس ActionBar، status bar، Stories و Filter Tabs محاسبه می‌کند؛ اما XtelGridView فقط ۴dp padding ثابت داشت و آن inset را به ارث نمی‌برد.

## مرحلهٔ ۲ — کدنویسی پچ
- Source interface در XtelGridView متد xtelTopInset() دریافت می‌کند.
- DialogsActivity مقدار واقعی page.listView.getPaddingTop() را از همان ViewPage برمی‌گرداند.
- XtelGridView مقدار top inset را به padding داخلی RecyclerListView اضافه می‌کند و در onMeasure، onSizeChanged و dispatchDraw دوباره همگام می‌کند تا با تغییر اندازه/نمایش کنترل‌های بالا به‌روز بماند.

## مرحلهٔ ۳ — بازبینی خودکار
- Grid همچنان روی همان DialogsAdapter بنا شده؛ ترتیب، فیلتر و pinning تغییر نمی‌کند.
- منطق ۴/۵ ستون، badge unread و آیکون preview مستقل حفظ شده است.
- سقف Ghost Preview همچنان ۲۰ پیام است؛ PDF-04 همین مقدار را درخواست کرده بود و برای PDF-17 بدون شاهد تغییر داده نمی‌شود.
- Run 32 (47061877975) exact-match تمام پچ‌ها و resource/manifest validation را با موفقیت گذراند؛ Java compile/APK build هنوز انجام نشده است.

## مرحلهٔ ۴ — مستندسازی
- فایل‌ها: patch_files/files/XtelGridView.java و patch_files/apply_patches.py.
- Backlog، Progress و Requirements به‌روز شدند.

## مرحلهٔ ۵ — حرکت به مورد بعدی
پس از validation، PDF-17 بسته می‌شود. مورد بعدی PDF-18 است: شناسایی حالت Rich Text/Canvas مرجع و یافتن مسیر فعال‌سازی آن در Telegram/Plus.
