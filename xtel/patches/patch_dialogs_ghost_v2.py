import pathlib as P, re
D = list(P.Path('TMessagesProj/src/main/java').rglob('DialogsActivity.java'))
if not D: raise SystemExit('G2_NO_DLG')
f = D[0]; t = f.read_text(encoding='utf-8')
if 'xtel_prefs' in t:
    print('G2_ALREADY'); raise SystemExit(0)
if 'ghostItem = menu.addItem(5,' not in t:
    raise SystemExit('G2_NO_INIT')
m = re.search(r'([ \t]*)ghostItem = menu\.addItem\(5,', t)
if not m: raise SystemExit('G2_NO_INIT_RE')
indent = m.group(1)
read_line = f'{indent}SharedConfig.xtelGhostMode = org.telegram.messenger.ApplicationLoader.applicationContext.getSharedPreferences("xtel_prefs", 0).getBoolean("ghost", false);\n'
t = t[:m.start()] + read_line + t[m.start():]
print('G2_READ_INSERTED')
old_save = 'try { SharedConfig.saveConfig(); } catch (Throwable ignored) {}'
if old_save in t:
    new_save = 'try { org.telegram.messenger.ApplicationLoader.applicationContext.getSharedPreferences("xtel_prefs", 0).edit().putBoolean("ghost", SharedConfig.xtelGhostMode).apply(); } catch (Throwable ignored) {}'
    t = t.replace(old_save, new_save, 1)
    print('G2_SAVE_REPLACED')
else:
    raise SystemExit('G2_NO_SAVE')
f.write_text(t, encoding='utf-8')
print('G2_OK')
