import pathlib as P, re
p = print
p('===DFDIAG_START===')
for f in P.Path('.').rglob('MessagesController.java'):
    try: t = f.read_text(errors='ignore')
    except: continue
    idx = t.find('class DialogFilter')
    if idx >= 0:
        p('MC_DIALOGFILTER_AT', str(f), 'INDEX', idx)
        p(t[idx:idx+2000])
        p('---END_CLASS_BODY---')
        break

for f in P.Path('.').rglob('DialogsActivity.java'):
    try: t = f.read_text(errors='ignore')
    except: continue
    L = t.splitlines()
    for i, l in enumerate(L, 1):
        if 'CAPSULE_FILTER' in l or 'includeBots' in l or 'includeChannels' in l:
            p(f'DLG_MATCH {i}:{l[:250]}')
    for i, l in enumerate(L, 1):
        if 'ArrayList<MessagesController.DialogFilter>' in l or 'ArrayList<DialogFilter>' in l or 'ArrayList<TLRPC.DialogFilter>' in l:
            p(f'DLG_FILTERS_TYPE {i}:{l[:250]}')
    for i, l in enumerate(L, 1):
        if 'getDialogFilters' in l and 'filters' in l:
            p(f'DLG_FILTERS_ASSIGN {i}:{l[:250]}')

for f in P.Path('.').rglob('*.java'):
    try: t = f.read_text(errors='ignore')
    except: continue
    if 'class TLRPC$DialogFilter' in t or 'class DialogFilter extends TLRPC$TL_dialogFilter' in t:
        p('TLRPC_FOUND', str(f))
        break
    if 'includeBots' in t and 'DialogFilter' in t:
        p('HINT_FIELD_FILE', str(f))
        for i, l in enumerate(t.splitlines(), 1):
            if 'includeBots' in l or 'includeChannels' in l or 'includeGroups' in l:
                p(f'{i}:{l[:200]}')
        break

p('===DFDIAG_END===')
print('DFDIAG_OK')
