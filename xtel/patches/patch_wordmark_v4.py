import pathlib as P, re
A = list(P.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if not A: raise SystemExit('V4_NOFILE')
f = A[0]; t = f.read_text(encoding='utf-8')
if 'applyXtelTitleV4' in t: print('V4_SKIP'); raise SystemExit(0)
print('V4_PRE lines={} apply={}'.format(len(t.splitlines()), len(re.findall('applyXtelTitle', t))))
t = re.sub(r'[ \t]*applyXtelTitle\w*\s*\([^;]*\)\s*;', '', t)
t = re.sub(r'[ \t]*(?:private|protected|public)\s+(?:static\s+)?(?:final\s+)?(?:android\.graphics\.Typeface|boolean)\s+xtel\w*[^\n]*\n', '', t)
removed = 0
while True:
    m = re.search(r'[ \t]*(?:private|public|protected)\s+(?:static\s+)?(?:void|[\w.<>]+)\s+applyXtelTitle\w*\s*\([^)]*\)\s*\{', t)
    if not m: break
    start = m.start(); brace = 0; i = m.end() - 1; found = False
    while i < len(t):
        if t[i] == '{': brace += 1
        elif t[i] == '}': brace -= 1
        if brace == 0 and i >= m.end() - 1:
            end = i + 1
            if end < len(t) and t[end] == '\n': end += 1
            t = t[:start] + t[end:]; removed += 1; found = True; break
        i += 1
    if not found: raise SystemExit('V4_BRACE_FAIL')
print('V4_REMOVED', removed)
refs = set(re.findall(r'applyXtelTitle\w*', t))
if refs: raise SystemExit('V4_LEFTOVER ' + str(sorted(refs)))
bad = [v for v in ['xtelIsXtel','xtelWordmarkInit','xtelWmInit','xtelDef','xtelWm','xtelDefV2','xtelWmV2','xtelDefV3','xtelWmV3','xtelWordmarkTypeface','xtelDefaultTitleTypeface'] if re.search(r'\b'+v+r'\b', t)]
if bad: raise SystemExit('V4_BADVARS ' + str(sorted(bad)))
stripped = re.sub(r'"(\\.|[^"\\])*"', '""', t)
stripped = re.sub(r"'(\\.|[^'\\])'", "''", stripped)
stripped = re.sub(r'/\*.*?\*/', '', stripped, flags=re.S)
stripped = re.sub(r'//[^\n]*', '', stripped)
if stripped.count('{') != stripped.count('}'): raise SystemExit('V4_UNBALANCED')
v4 = '''    private android.graphics.Typeface xtelDefV4, xtelWmV4;
    private void applyXtelTitleV4(CharSequence v) {
        boolean is = v != null && "Xtel".contentEquals(v.toString().trim());
        if (xtelDefV4 == null) xtelDefV4 = android.graphics.Typeface.DEFAULT_BOLD;
        for (int i = 0; i < 2; i++) {
            if (titleTextView[i] == null) continue;
            if (is) {
                titleTextView[i].setTag("xtel_wordmark");
                final org.telegram.ui.ActionBar.SimpleTextView tv = titleTextView[i];
                tv.post(new Runnable() {
                    @Override public void run() {
                        if (!"xtel_wordmark".equals(tv.getTag())) return;
                        if (xtelWmV4 == null) {
                            try {
                                xtelWmV4 = androidx.core.content.res.ResourcesCompat.getFont(
                                    tv.getContext(),
                                    org.telegram.messenger.R.font.special_elite);
                            } catch (Throwable e) { }
                        }
                        android.text.SpannableString ss = new android.text.SpannableString("Xtel");
                        ss.setSpan(new android.text.style.RelativeSizeSpan(0.52f), 1, 4, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                        tv.setText(ss);
                        if (xtelWmV4 != null) tv.setTypeface(xtelWmV4);
                    }
                });
            } else {
                titleTextView[i].setTag(null);
                titleTextView[i].setTypeface(xtelDefV4);
            }
        }
    }
'''
m = re.search(r'^[ \t]*(?:private|protected|public)\s+(?:final\s+)?SimpleTextView\s*(?:\[\s*\]\s+)?titleTextView(?:\s*\[\s*\])?[^\n]*\n', t, re.M)
if m:
    t = t[:m.end()] + v4 + '\n' + t[m.end():]
else:
    m = re.search(r'^[ \t]*public\s+void\s+setTitle\s*\([^)]*CharSequence', t, re.M)
    if not m: raise SystemExit('V4_NOANCHOR')
    t = t[:m.start()] + v4 + '\n' + t[m.start():]
t = re.sub(r'(^[ \t]*public\s+void\s+setTitle\s*\([^)]*CharSequence\s+(\w+)[^)]*\)\s*\{)', lambda mm: mm.group(1) + ' applyXtelTitleV4(' + mm.group(2) + ');', t, flags=re.M)
if t.count('applyXtelTitleV4(') < 2: raise SystemExit('V4_NOCALL')
if 'private void applyXtelTitleV4(' not in t: raise SystemExit('V4_NOMETHOD')
f.write_text(t, encoding='utf-8')
print('V4_OK lines={} calls={}'.format(len(t.splitlines()), t.count('applyXtelTitleV4(')))
