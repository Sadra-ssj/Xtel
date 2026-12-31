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
         'filters.get(a).isBots() ? "\\uD83E\\uDD16" : '
         'filters.get(a).isChannels() ? "\\uD83D\\uDCE2" : '
         'filters.get(a).isGroups() ? "\\uD83D\\uDC65" : '
         'filters.get(a).isFavourites() ? "\\u2B50" : '
         'filters.get(a).isContacts() ? "\\uD83D\\uDC64" : '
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
