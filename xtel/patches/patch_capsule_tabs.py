import pathlib as P, re
MC=next(P.Path('TMessagesProj/src/main/java').rglob('MessagesController.java'))
mt=MC.read_text(encoding='utf-8')
FLAGS=set(re.findall(r'\bint\s+(DIALOG_FILTER_FLAG_\w+)\s*=',mt))
print('DF_FLAGS_CNT',len(FLAGS))
for f in sorted(FLAGS):print('DF_FLAG',f)
REQ=['DIALOG_FILTER_FLAG_BOTS','DIALOG_FILTER_FLAG_CHANNELS','DIALOG_FILTER_FLAG_GROUPS']
MISSING=[f for f in REQ if f not in FLAGS]
if MISSING:print('DF_MISSING',MISSING);raise SystemExit('CAPSULE_FLAGS_MISSING')
HAS_C='DIALOG_FILTER_FLAG_CONTACTS' in FLAGS
print('DF_HAS_CONTACTS',HAS_C)
E_ALL='\\uD83D\\uDCAC';E_BOT='\\uD83E\\uDD16';E_CHAN='\\uD83D\\uDCE2'
E_GRP='\\uD83D\\uDC65';E_USER='\\uD83D\\uDC64';E_FOLD='\\uD83D\\uDCC1'
F='filters.get(a).flags'
ex=f'({F} & MessagesController.DIALOG_FILTER_FLAG_BOTS) != 0 ? "{E_BOT}" : ({F} & MessagesController.DIALOG_FILTER_FLAG_CHANNELS) != 0 ? "{E_CHAN}" : ({F} & MessagesController.DIALOG_FILTER_FLAG_GROUPS) != 0 ? "{E_GRP}" : '
if HAS_C:ex+=f'({F} & MessagesController.DIALOG_FILTER_FLAG_CONTACTS) != 0 ? "{E_USER}" : '
ex+=f'"{E_FOLD}"'
D=next(P.Path('TMessagesProj/src/main/java').rglob('DialogsActivity.java'))
t=D.read_text(encoding='utf-8')
if 'DIALOG_FILTER_FLAG_BOTS' in t and 'filters.get(a).flags' in t:print('CAPSULE_ALREADY');raise SystemExit(0)
OLD_F='filterTabsView.addTab(a, filters.get(a).localId, filters.get(a).name, false, filters.get(a).locked);'
NEW_F=f'filterTabsView.addTab(a, filters.get(a).localId, ({ex}), false, filters.get(a).locked);'
if OLD_F not in t:raise SystemExit('CAPSULE_OLD_F_MISS')
t=t.replace(OLD_F,NEW_F,1);print('CAPSULE_FILTER_OK')
OLD_A='filterTabsView.addTab(a, 0, LocaleController.getString(R.string.FilterAllChats), true, filters.get(a).locked);'
NEW_A=f'filterTabsView.addTab(a, 0, "{E_ALL}", true, filters.get(a).locked);'
if OLD_A in t:t=t.replace(OLD_A,NEW_A,1);print('CAPSULE_ALL_OK')
else:print('CAPSULE_ALL_MISS')
D.write_text(t,encoding='utf-8')
FT=next(P.Path('TMessagesProj/src/main/java').rglob('FilterTabsView.java'))
ftt=FT.read_text(encoding='utf-8')
ns=ftt.count('LocaleController.getString(R.string.FilterAllChatsShort)')
na=ftt.count('LocaleController.getString(R.string.FilterAllChats)')
if ns or na:
    ftt=ftt.replace('LocaleController.getString(R.string.FilterAllChatsShort)',f'"{E_ALL}"')
    ftt=ftt.replace('LocaleController.getString(R.string.FilterAllChats)',f'"{E_ALL}"')
    FT.write_text(ftt,encoding='utf-8');print('CAPSULE_FT_OK',ns,na)
else:print('CAPSULE_FT_SKIP')
print('CAPSULE_DONE')
