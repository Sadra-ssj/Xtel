import pathlib as P

AB = list(P.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if not AB: raise SystemExit('FD_NO_AB')
f = AB[0]; t = f.read_text(encoding='utf-8')
if 'xtelFontDiagToast' in t: print('FD_ALREADY'); raise SystemExit(0)

anchor = 'private android.graphics.Typeface xtelDefV4, xtelWmV4;'
if anchor not in t: raise SystemExit('FD_NO_ANCHOR')
t = t.replace(anchor, anchor + '\n    private boolean xtelFontDiagToast = false;', 1)

needle = 'if (xtelWmV4 != null) tv.setTypeface(xtelWmV4);'
if needle not in t: raise SystemExit('FD_NO_NEEDLE')

insert = '''if (xtelWmV4 != null) tv.setTypeface(xtelWmV4);
                        if (!xtelFontDiagToast) {
                            xtelFontDiagToast = true;
                            try {
                                String mm = xtelWmV4 == null ? "FONT_NULL" : "FONT_OK";
                                android.widget.Toast.makeText(tv.getContext(), mm, android.widget.Toast.LENGTH_LONG).show();
                            } catch (Throwable ignored) {}
                        }'''

t = t.replace(needle, insert, 1)
f.write_text(t, encoding='utf-8')
print('FD_OK')
