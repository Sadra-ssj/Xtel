# stage-66 — اصلاح کوتیشن Java در پچ Proxy پس از Release Run 41

- تاریخ: 2026-12-03
- مرجع: PDF-10؛ مانع بیلد مشترک هر دو ABI
- اجرای بررسی‌شده: [Xtel release build #41](https://github.com/Sadra-ssj/Xtel/actions/runs/47065945653)
- شاخه: `feature/b8-chat-folders-sort`

## یافتهٔ Run 41
- هر دو ABI از مرحلهٔ clone، اعمال patch، تنظیم package، SDK و آماده‌سازی کلید امضا عبور کردند.
- هر دو ABI در `DialogsActivity.java:13939` هنگام `compileReleaseJavaWithJavac` شکست خوردند.
- متن تولیدشده توسط patcher دارای `\\\"proxy_enabled\\\"` بود؛ backslashهای اضافی در فایل Java باعث `illegal character '\\'` و `unclosed string literal` شدند.
- مرحلهٔ Collect APK و Sign/Verify اجرا نشد؛ هیچ APK قابل انتشار از Run 41 ساخته نشد.
- خطای قبلی PDF-03 در `MessagesController.java` در Run 41 تکرار نشد؛ بنابراین اصلاح brace مرحلهٔ ۶۵ از مانع کامپایل قبلی عبور کرده، اما پذیرش کامل PDF-03 هنوز به Release سبز و تست رفتار مرتب‌سازی وابسته است.

## اصلاح
- در `patch_files/apply_patches.py` رشتهٔ تولید Proxy به کوتیشن معمولی Java تغییر کرد:
  `proxyEditor.putBoolean("proxy_enabled", enabled).commit();`
- فقط escaping رشتهٔ تولیدی اصلاح شد؛ منطق Proxy و منطق مرتب‌سازی PDF-03 تغییر نکردند.

## اعتبارسنجی و ادامه
- تغییر در مولد patch ثبت شد.
- Release workflow باید patch archive را از روی `patch_files/` بازسازی و `make_zip.py --check` را اجرا کند.
- پس از این گزارش، marker Release تغییر می‌کند تا validation و Release تازه اجرا شوند.
- معیار پذیرش: Patch Validation سبز، کامپایل هر دو ABI، تولید APK، zipalign، امضای کلید Xtel و موفقیت `apksigner verify`.
- تا تحقق همهٔ این موارد، APK نهایی اعلام نمی‌شود.
