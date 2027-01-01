import pathlib as P

D = list(P.Path('.').rglob('DialogsActivity.java'))[0]
t = D.read_text(encoding='utf-8')

old_all = 'filterTabsView.addTab(a, 0, LocaleController.getString(R.string.FilterAllChats), true, filters.get(a).locked);'
new_all = 'filterTabsView.addTab(a, 0, "\\uD83D\\uDCAC", true, filters.get(a).locked);'

if old_all not in t:
    raise SystemExit('CAPSULE_ALL_DLG_MISS')
t = t.replace(old_all, new_all, 1)
print('CAPSULE_ALL_DLG_OK')

old_f = 'filterTabsView.addTab(a, filters.get(a).localId, filters.get(a).name, false, filters.get(a).locked);'
new_f = ('filterTabsView.addTab(a, filters.get(a).localId, ('
         'filters.get(a).includeBots ? "\\uD83E\\uDD16" : '
         'filters.get(a).includeChannels ? "\\uD83D\\uDCE2" : '
         'filters.get(a).includeGroups ? "\\uD83D\\uDC65" : '
         'false ? "\\u2B50" : '
         'filters.get(a).includeContacts ? "\\uD83D\\uDC64" : '
         '"\\uD83D\\uDCC1"), '
         'false, filters.get(a).locked);')

if old_f not in t:
    raise SystemExit('CAPSULE_FILTER_DLG_MISS')
t = t.replace(old_f, new_f, 1)
print('CAPSULE_FILTER_DLG_OK')

D.write_text(t, encoding='utf-8')
print('CAPSULE_DLG_OK')

FT = list(P.Path('.').rglob('FilterTabsView.java'))[0]
ftt = FT.read_text(encoding='utf-8')

c1 = ftt.count('LocaleController.getString(R.string.FilterAllChatsShort)')
c2 = ftt.count('LocaleController.getString(R.string.FilterAllChats)')

ftt = ftt.replace('LocaleController.getString(R.string.FilterAllChatsShort)', '"\\uD83D\\uDCAC"')
ftt = ftt.replace('LocaleController.getString(R.string.FilterAllChats)', '"\\uD83D\\uDCAC"')

FT.write_text(ftt, encoding='utf-8')
print(f'CAPSULE_FT_OK short={c1} all={c2}')

print('CAPSULE_OK')

import pathlib as _cpP
import re as _cpRe
_cpFound = False
_cpFields = []
for _cpF in _cpP.Path('.').rglob('*.java'):
    try:
        _cpT = _cpF.read_text(errors='ignore')
        if 'class DialogFilter' in _cpT and 'includeBots' in _cpT:
            _cpFound = True
            _cpFields = _cpRe.findall(r'public\s+(?:boolean|int|Boolean)\s+((?:include|is|has|exclude)\w+)\s*;', _cpT)
            print('DF_FIELDS_CLASS_IN', str(_cpF))
            print('DF_FIELDS_LIST', sorted(set(_cpFields))[:50])
            break
    except: pass
if not _cpFound:
    print('DF_FIELDS_NOT_FOUND')
    raise SystemExit('DF_FIELDS_NOT_FOUND')
if 'includeBots' not in _cpFields or 'includeChannels' not in _cpFields or 'includeGroups' not in _cpFields:
    print('DF_FIELDS_MISSING_NEEDED')
    raise SystemExit('DF_FIELDS_MISSING_NEEDED')
print('DF_FIELDS_VERIFIED')
