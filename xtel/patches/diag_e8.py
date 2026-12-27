import pathlib as P
def p(*a): print(*a)
p('===DIAG_E8_START===')
A = list(P.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if A:
    t = A[0].read_text(errors='ignore')
    p('AB_LEN', len(t))
    for k in ['applyXtelTitleTypefaceV2','WM_FONT_LOADED','tv.getContext','ApplicationLoader.applicationContext','xtelWmV2','titleTextView','xtelDefV2']:
        p('COUNT', k, t.count(k))
    m = t.find('private void applyXtelTitleTypefaceV2')
    if m >= 0:
        p('===V2_HOOK===')
        p(t[m:m+2000])
        p('===V2_HOOK_END===')
    else:
        p('V2_HOOK_NOT_FOUND')
else:
    p('AB_NOFILE')
fg = P.Path('TMessagesProj/src/main/res/drawable/ic_xtel_fg.xml')
if fg.exists():
    s = fg.read_text()
    p('FG_LEN', len(s))
    p('===FG_XML===')
    p(s[:400])
    p('===FG_XML_END===')
else:
    p('FG_NOT_FOUND')
for n in ['patch_wordmark.py','patch_splash_v21.py','gen_icons.py']:
    f = P.Path('xtel/patches')/n
    if f.exists():
        s = f.read_text()
        p('===SCRIPT', n, 'LEN', len(s), '===')
        p(s[:2500])
        if len(s) > 2500: p('...trunc', len(s))
aa = P.Path('xtel/patches/apply_all.py')
if aa.exists():
    p('===APPLY_ALL===')
    p(aa.read_text())
p('===DIAG_E8_END===')
print('DIAG_E8_OK')
