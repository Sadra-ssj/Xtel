import pathlib, re
A = list(pathlib.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if A:
    f = A[0]; t = f.read_text(); o = t
    # Fix known-bad method call: SimpleTextView.getTypeface() does not exist
    t = t.replace('android.graphics.Typeface c = titleTextView[0].getTypeface();', 'android.graphics.Typeface c = null;')
    t = t.replace('android.graphics.Typeface c = titleTextView[1].getTypeface();', 'android.graphics.Typeface c = null;')
    # Defensive: fail fast if getTypeface sneaks back (compile will fail)
    if re.search(r'titleTextView\[[^\]]+\]\.getTypeface\s*\(', t):
        raise SystemExit('WORDMARK_DEFENSIVE_FAIL: getTypeface on titleTextView detected')
    if t != o:
        f.write_text(t); print('WORDMARK_FIX_OK')
    else:
        print('WORDMARK_FIX_NOCHANGE')
else:
    print('WORDMARK_FIX_NOFILE')
