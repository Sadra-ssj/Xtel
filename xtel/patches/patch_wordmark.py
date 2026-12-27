import pathlib, re
A = list(pathlib.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if A:
    f = A[0]; t = f.read_text(); o = t
    # Fix known-bad method call: SimpleTextView.getTypeface() does not exist
    t = t.replace('android.graphics.Typeface c = titleTextView[0].getTypeface();', 'android.graphics.Typeface c = null;')
    t = t.replace('android.graphics.Typeface c = titleTextView[1].getTypeface();', 'android.graphics.Typeface c = null;')
    # Defensive: fail fast if getTypeface sneaks back
    if re.search(r'titleTextView\[[^\]]+\]\.getTypeface\s*\(', t):
        raise SystemExit('WORDMARK_DEFENSIVE_FAIL: getTypeface on titleTextView detected')
    # Font diagnostic: prefer tv.getContext() over ApplicationLoader when V2 body present
    t2 = re.sub(
        r'xtelWmV2\s*=\s*androidx\.core\.content\.res\.ResourcesCompat\.getFont\(\s*org\.telegram\.messenger\.ApplicationLoader\.applicationContext\s*,\s*org\.telegram\.messenger\.R\.font\.special_elite\s*\)\s*;',
        'android.content.Context _ctx = tv.getContext(); xtelWmV2 = androidx.core.content.res.ResourcesCompat.getFont(_ctx, org.telegram.messenger.R.font.special_elite); android.util.Log.e("XTEL", "WM_FONT_LOADED=" + (xtelWmV2 != null));',
        t)
    t2 = re.sub(
        r'if\s*\(\s*xtelWmV2\s*!=\s*null\s*\)\s*tv\.setTypeface\(xtelWmV2\)\s*;',
        'if (xtelWmV2 != null) { tv.setTypeface(xtelWmV2); android.util.Log.e("XTEL", "WM_TYPE_OK"); } else { android.util.Log.e("XTEL", "WM_TYPE_SKIP"); }',
        t2)
    # Also fix V1 central helper ApplicationLoader path when present
    t2 = re.sub(
        r'xtelWordmarkTypeface\s*=\s*androidx\.core\.content\.res\.ResourcesCompat\.getFont\(\s*org\.telegram\.messenger\.ApplicationLoader\.applicationContext\s*,\s*org\.telegram\.messenger\.R\.font\.special_elite\s*\)\s*;',
        'android.content.Context _ctxW = titleTextView[0] != null ? titleTextView[0].getContext() : org.telegram.messenger.ApplicationLoader.applicationContext; xtelWordmarkTypeface = androidx.core.content.res.ResourcesCompat.getFont(_ctxW, org.telegram.messenger.R.font.special_elite); android.util.Log.e("XTEL", "WM_FONT_LOADED=" + (xtelWordmarkTypeface != null));',
        t2)
    if t2 != o:
        f.write_text(t2)
        if 'WM_FONT_LOADED' in t2 or 'WORDMARK_FIX' in str(t2 != t):
            print('WORDMARK_FIX_OK')
        else:
            print('WORDMARK_FIX_OK')
    else:
        print('WORDMARK_FIX_NOCHANGE')
else:
    print('WORDMARK_FIX_NOFILE')
