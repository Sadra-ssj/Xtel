import pathlib as P,re
p=print
p('===M22D_START===')
FT=list(P.Path('.').rglob('FilterTabsView.java'))
if FT:
 t=FT[0].read_text(errors='ignore');L=t.splitlines()
 p('FT',len(L))
 for i,l in enumerate(L,1):
  if re.search(r'class\s+Tab\b|void\s+addTab|setTitle|onDraw|drawText|setCompound|ImageView|setIcon',l):p(f'{i}:{l[:180]}')
 for i,l in enumerate(L,1):
  if 'void addTab' in l:
   for j in range(i,min(i+35,len(L)+1)):p(f'A{j}:{L[j-1][:160]}')
DLG=list(P.Path('.').rglob('DialogsActivity.java'))
if DLG:
 for i,l in enumerate(DLG[0].read_text(errors='ignore').splitlines(),1):
  if 'filterTabsView.addTab' in l:p(f'DA{i}:{l[:200]}')
FC=list(P.Path('.').rglob('Filter.java'))
if FC:
 for m in re.findall(r'public\s+boolean\s+(is\w+)\s*\(',FC[0].read_text(errors='ignore')):p('F '+m)
AB=list(P.Path('.').rglob('ActionBar.java'))
if AB:
 L=AB[0].read_text(errors='ignore').splitlines()
 for i,l in enumerate(L,1):
  if re.search(r'new\s+ActionBarMenu|backButtonImageView.*(?:Layout|Padding)|createFrame.*backButton',l):p(f'B{i}:{l[:180]}')
p('===M22D_END===')
p('M22D_OK')
