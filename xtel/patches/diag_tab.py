import pathlib as P
p = print
p('===TABDIAG_START===')
FT = list(P.Path('.').rglob('FilterTabsView.java'))
if not FT:
    p('FT_NOT_FOUND')
else:
    t = FT[0].read_text(errors='ignore'); L = t.splitlines()
    p('TOTAL_LINES', len(L))
    for i, l in enumerate(L, 1):
        if 100 <= i <= 300:
            p(f'{i}:{l[:220]}')
p('===TABDIAG_END===')
print('TABDIAG_OK')
