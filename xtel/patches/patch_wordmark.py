import pathlib, re
A = list(pathlib.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if A:
    f = A[0]; t = f.read_text()
    if 'applyXtelTitleTypefaceV2' not in t:
        new_hook = '''private android.graphics.Typeface xtelDefV2, xtelWmV2;
    private void applyXtelTitleTypefaceV2(CharSequence v) {
        boolean is = v != null && "Xtel".contentEquals(v.toString().trim());
        if (titleTextView[0] != null && xtelDefV2 == null) {
            android.graphics.Typeface c = titleTextView[0].getTypeface();
            xtelDefV2 = c != null ? c : android.graphics.Typeface.DEFAULT_BOLD;
        }
        if (xtelDefV2 == null) xtelDefV2 = android.graphics.Typeface.DEFAULT_BOLD;
        for (int i = 0; i < 2; i++) {
            if (titleTextView[i] == null) continue;
            if (is) {
                titleTextView[i].setTag("xtel_wordmark");
                final org.telegram.ui.ActionBar.SimpleTextView tv = titleTextView[i];
                tv.post(new Runnable() { @Override public void run() {
                    if (!"xtel_wordmark".equals(tv.getTag())) return;
                    if (xtelWmV2 == null) {
                        try {
                            xtelWmV2 = androidx.core.content.res.ResourcesCompat.getFont(
                                org.telegram.messenger.ApplicationLoader.applicationContext,
                                org.telegram.messenger.R.font.special_elite);
                        } catch (Throwable e) { xtelWmV2 = null; }
                    }
                    android.text.SpannableString ss = new android.text.SpannableString("Xtel");
                    ss.setSpan(new android.text.style.RelativeSizeSpan(0.52f), 1, 4, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                    tv.setText(ss);
                    if (xtelWmV2 != null) tv.setTypeface(xtelWmV2);
                }});
            } else {
                titleTextView[i].setTag(null);
                titleTextView[i].setTypeface(xtelDefV2);
            }
        }
    }
'''
        m = re.search(r'public\s+void\s+setTitle\s*\(', t)
        if m:
            t = t[:m.start()] + new_hook + '\n    ' + t[m.start():]
        t = re.sub(r'(public\s+void\s+setTitle\s*\([^)]*CharSequence\s+(\w+)[^)]*\)\s*\{)', lambda mm: mm.group(1) + ' applyXtelTitleTypefaceV2(' + mm.group(2) + ');', t)
        f.write_text(t)
        print('WORDMARK_V2_OK')
    else:
        print('WORDMARK_V2_SKIP')
else:
    print('WORDMARK_V2_NOFILE')
