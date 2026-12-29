import pathlib as P, re
R = P.Path
SC = list(R('TMessagesProj/src/main/java').rglob('SharedConfig.java'))
if not SC: raise SystemExit('GHOST_NO_SC')
scf = SC[0]; sct = scf.read_text(encoding='utf-8')
if 'xtelGhostMode' not in sct:
    m = re.search(r'(public\s+class\s+SharedConfig\s*\{)', sct)
    if not m: raise SystemExit('GHOST_NO_SC_CLASS')
    sct = sct[:m.end()] + '\n    public static boolean xtelGhostMode = false;\n' + sct[m.end():]
    scf.write_text(sct, encoding='utf-8'); print('GHOST_SC_ADDED')
else: print('GHOST_SC_SKIP')
D = list(R('TMessagesProj/src/main/java').rglob('DialogsActivity.java'))
if not D: raise SystemExit('GHOST_NO_DLG')
f = D[0]; t = f.read_text(encoding='utf-8')
if 'ghostItem = menu.addItem(5' in t: print('GHOST_DLG_ALREADY'); raise SystemExit(0)
sm = re.search(r'([ \t]*)(searchItem\s*=\s*menu\.addItem\s*\()', t)
if not sm: raise SystemExit('GHOST_NO_SEARCH')
indent = sm.group(1)
add_code = f'{indent}ghostItem = menu.addItem(5, SharedConfig.xtelGhostMode ? R.drawable.xtel_ghost_on : R.drawable.xtel_ghost_off);\n{indent}ghostItem.setContentDescription("Ghost Mode");\n'
t = t[:sm.start()] + add_code + t[sm.start():]
print('GHOST_MENU_ADDED')
field_anchors = [r'([ \t]*private\s+MenuDrawable\s+menuDrawable\s*;)', r'([ \t]*private\s+ActionBarMenuItem\s+searchItem\s*;)', r'([ \t]*private\s+ActionBarMenuItem\s+optionsItem\s*;)']
field_added = False
for pat in field_anchors:
    fm = re.search(pat, t)
    if fm:
        t = t[:fm.end()] + '\n    private ActionBarMenuItem ghostItem;' + t[fm.end():]
        field_added = True; print('GHOST_FIELD_ADDED'); break
if not field_added:
    cm = re.search(r'(public\s+class\s+DialogsActivity\s+extends[^{]*\{)', t)
    if not cm: raise SystemExit('GHOST_NO_FIELD_ANCHOR')
    t = t[:cm.end()] + '\n    private ActionBarMenuItem ghostItem;' + t[cm.end():]
    print('GHOST_FIELD_AT_CLASS')
opts_pos = t.find('menu.addItem(4, R.drawable.ic_ab_other)')
if opts_pos < 0: raise SystemExit('GHOST_NO_OPTS')
sub = t[opts_pos:]
om = re.search(r'(public\s+void\s+onItemClick\s*\(\s*int\s+id\s*\)\s*\{)', sub)
if not om: raise SystemExit('GHOST_NO_HANDLER')
handler = '''
                if (id == 5) {
                    SharedConfig.xtelGhostMode = !SharedConfig.xtelGhostMode;
                    try { SharedConfig.saveConfig(); } catch (Throwable ignored) {}
                    if (ghostItem != null) {
                        ghostItem.setIcon(SharedConfig.xtelGhostMode ? R.drawable.xtel_ghost_on : R.drawable.xtel_ghost_off);
                        ghostItem.setContentDescription(SharedConfig.xtelGhostMode ? "Ghost Mode ON" : "Ghost Mode OFF");
                    }
                    return;
                }
'''
insert_at = opts_pos + om.end()
t = t[:insert_at] + handler + t[insert_at:]
print('GHOST_HANDLER_ADDED')
f.write_text(t, encoding='utf-8')
print('GHOST_OK')
