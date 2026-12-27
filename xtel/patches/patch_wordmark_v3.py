import pathlib, re
A = list(pathlib.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if A:
    f = A[0]; t = f.read_text(); o = t
    # Disable V1 hook calls (leave method as dead code)
    t = re.sub(r'\s*applyXtelTitleTypeface\s*\([^;]*\)\s*;', '', t)
    # Add V3 hook before first public setTitle
    v3 = '''
    private android.graphics.Typeface xtelDefV3, xtelWmV3;
    private void applyXtelTitleV3(CharSequence v) {
        boolean is = v != null && "Xtel".contentEquals(v.toString().trim());
        if (xtelDefV3 == null) xtelDefV3 = android.graphics.Typeface.DEFAULT_BOLD;
        for (int i = 0; i < 2; i++) {
            if (titleTextView[i] == null) continue;
            if (is) {
                titleTextView[i].setTag("xtel_wordmark");
                final org.telegram.ui.ActionBar.SimpleTextView tv = titleTextView[i];
                tv.post(new Runnable() { @Override public void run() {
                    if (!"xtel_wordmark".equals(tv.getTag())) return;
                    if (xtelWmV3 == null) {
                        try {
                            xtelWmV3 = androidx.core.content.res.ResourcesCompat.getFont(
                                tv.getContext(),
                                org.telegram.messenger.R.font.special_elite);
                            if (xtelWmV3 != null) android.util.Log.e("XTEL", "FONT_LOADED=true");
                        } catch (Throwable e) {
                            android.util.Log.e("XTEL", "FONT_ERR=" + e.getMessage());
                        }
                    }
                    android.text.SpannableString ss = new android.text.SpannableString("Xtel");
                    ss.setSpan(new android.text.style.RelativeSizeSpan(0.52f), 1, 4, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                    tv.setText(ss);
                    if (xtelWmV3 != null) tv.setTypeface(xtelWmV3);
                }});
            } else {
                titleTextView[i].setTag(null);
                titleTextView[i].setTypeface(xtelDefV3);
            }
        }
    }
'''
    m = re.search(r'public\s+void\s+setTitle\s*\(', t)
    if m:
        t = t[:m.start()] + v3 + '\n    ' + t[m.start():]
    t = re.sub(r'(public\s+void\s+setTitle\s*\([^)]*CharSequence\s+(\w+)[^)]*\)\s*\{)',
               lambda mm: mm.group(1) + ' applyXtelTitleV3(' + mm.group(2) + ');', t)
    if t != o:
        f.write_text(t); print('WORDMARK_V3_OK')
    else:
        print('WORDMARK_V3_NOCHANGE')
else:
    print('WORDMARK_V3_NOFILE')
