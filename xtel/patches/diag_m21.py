import pathlib as P, re
def p(*a): print(*a)
p('===M21_DIAG_START===')
D = list(P.Path('TMessagesProj/src/main/java').rglob('DialogsActivity.java'))
if D:
    t = D[0].read_text(errors='ignore'); L = t.splitlines()
    p('DLG_LINES', len(L))
    p('--- actionBar.setTitle calls')
    for i,l in enumerate(L,1):
        if re.search(r'actionBar\.setTitle', l): p(f'{i}:{l[:200]}')
    p('--- actionBar.setBackButtonDrawable')
    for i,l in enumerate(L,1):
        if re.search(r'setBackButtonDrawable|menuDrawable|backDrawable', l): p(f'{i}:{l[:200]}')
    p('--- menu items (addItem / menu.add)')
    for i,l in enumerate(L,1):
        if re.search(r'(actionBar\.createMenu|\bmenu\.add\b|addItem\()', l): p(f'{i}:{l[:200]}')
    p('--- onItemClick (3-dot menu handler)')
    for i,l in enumerate(L,1):
        if re.search(r'onItemClick\s*\(\s*int\s+id', l): p(f'{i}:{l[:200]}')
    p('--- filterTabsView')
    for i,l in enumerate(L,1):
        if 'filterTabsView' in l and any(k in l for k in ('addTab','setTabs','new FilterTabsView','setDelegate','updateTabs')): p(f'{i}:{l[:200]}')
else: p('DLG_NOFILE')

AB = list(P.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if AB:
    t = AB[0].read_text(errors='ignore'); L = t.splitlines()
    p('AB_LINES', len(L))
    p('--- back button layout')
    for i,l in enumerate(L,1):
        if re.search(r'(backButtonImageView|LayoutHelper\.createFrame.*Gravity\.LEFT)', l): p(f'{i}:{l[:200]}')
else: p('AB_NOFILE')

FT = list(P.Path('TMessagesProj/src/main/java').rglob('FilterTabsView.java'))
if FT:
    p('FT_FILES', [str(x) for x in FT])
    t = FT[0].read_text(errors='ignore'); L = t.splitlines()
    p('FT_LINES', len(L))
    p('--- addTab / setTitle / icon')
    for i,l in enumerate(L,1):
        if re.search(r'(addTab|updateTab|setTitle|icon|ImageView|TextView|TabInfo)', l): p(f'{i}:{l[:200]}')
else: p('FT_NOFILE')

MC = list(P.Path('TMessagesProj/src/main/java').rglob('MessagesController.java'))
if MC:
    t = MC[0].read_text(errors='ignore')
    p('--- MessagesController xtel-like flags')
    for pat in ['onlinePrivacyHidden','typingPrivacyHidden','readReceiptsHidden','ghostMode','hideOnline']:
        p(pat, t.count(pat))
p('===M21_DIAG_END===')
print('M21_DIAG_OK')
