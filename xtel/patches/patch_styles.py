import pathlib,re
H=['3581e3','3685fa','3e88f7','527da3'];N='E91E78';dn=int.from_bytes(bytes.fromhex('ff'+N),'big',signed=True)
def f(p):
 t=p.read_text();tot=0
 for h in H:
  dh=int.from_bytes(bytes.fromhex('ff'+h),'big',signed=True)
  t,c=re.subn(rf'0x[fF]{{2}}{h}','0xff'+N,t,flags=re.I);tot+=c
  t,c=re.subn(rf'#?(?:[fF]{{2}})?{h}','#'+N,t,flags=re.I);tot+=c
  t,c=re.subn(rf'(?<![0-9]){dh}(?![0-9])',str(dn),t);tot+=c
 p.write_text(t);return tot
tot=0
for p in pathlib.Path('TMessagesProj/src/main/java/org/telegram/ui').rglob('*.java'):
 if 'Theme' in p.name or 'Color' in p.name:tot+=f(p)
p=pathlib.Path('TMessagesProj/src/main/res/values/styles.xml');t=p.read_text();t2=re.sub(r'#?(?:[fF]{2})?527da3','#'+N,t);p.write_text(t2);tot+=t2!=t
print('PINK',tot)
for fn in ['org/telegram/ui/DialogsActivity.java','org/telegram/ui/ActionBar/ActionBar.java']:
 p=pathlib.Path('TMessagesProj/src/main/java')/fn
 if p.exists():
  print('===UI',fn);n=0
  for i,l in enumerate(p.read_text().splitlines(),1):
   if re.search(r'setTitle|titleTextView|setActionBarTitle|AppName',l):
    print(i,l[:200]);n+=1
    if n>=25:break
