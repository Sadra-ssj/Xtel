import pathlib as P,re,urllib.request,time,subprocess,sys
R=P.Path
def tgt(h):
 r,g,b=int(h[:2],16),int(h[2:4],16),int(h[4:6],16)
 return 'FFD6E7' if (0.299*r+0.587*g+0.114*b)>=160 else 'E91E78'
p=R('TMessagesProj/src/main/res/font');p.mkdir(parents=True,exist_ok=True)
if not (p/'special_elite.ttf').exists():
 d=None
 for i in range(3):
  try:d=urllib.request.urlopen('https://github.com/google/fonts/raw/main/apache/specialelite/SpecialElite-Regular.ttf',timeout=60).read();break
  except:time.sleep(2)
 if d:(p/'special_elite.ttf').write_bytes(d);print('FONT_OK',len(d))
 else:print('FONT_FAIL')
_fp = p/'special_elite.ttf'
if _fp.exists():
 _b = _fp.read_bytes()[:4]
 print('FONT_MAGIC', _b.hex())
 if _b not in (b'\x00\x01\x00\x00', b'true', b'OTTO', b'ttcf'):
  raise SystemExit('FONT_BAD_MAGIC: ' + _b.hex())
c=R('TMessagesProj/src/main/res/values/colors.xml');t=c.read_text()
if 'xtel_pink' not in t:c.write_text(t.replace('</resources>','    <color name="xtel_pink">#E91E78</color>\n</resources>'))
J=R('TMessagesProj/src/main/java/org/telegram/ui')
blue=set()
for f in J.rglob('*.java'):
 try:t=f.read_text(errors='ignore')
 except:continue
 for h in re.findall(r'0xff([0-9a-fA-F]{6})',t):
  r,g,b=int(h[:2],16),int(h[2:4],16),int(h[4:6],16)
  if b>r+25 and b>g:blue.add(h.lower())
print('SCAN',len(blue))
tot=0
for f in J.rglob('*.java'):
 try:t=f.read_text(errors='ignore')
 except:continue
 o=t
 for h in blue:t=re.sub('0x[fF]{2}'+h,'0xff'+tgt(h),t,flags=re.I)
 if t!=o:f.write_text(t);tot+=1
print('THEME_FILES',tot)
S=R('TMessagesProj/src/main/res/values/styles.xml');t=S.read_text();o=t
for h in re.findall(r'#(?:ff)?([0-9a-fA-F]{6})',t,flags=re.I):
 r,g,b=int(h[:2],16),int(h[2:4],16),int(h[4:6],16)
 if b>r+25 and b>g:t=re.sub(r'#(?:[fF]{2})?'+h,'#'+tgt(h.lower()),t,flags=re.I)
if t!=o:S.write_text(t);print('STYLES_OK')
n=0
for f in R('.').rglob('strings.xml'):
 if '.git' in str(f):continue
 t=f.read_text(errors='ignore')
 t2=re.sub(r'(<string[^>]*name="AppName(?:Beta)?"[^>]*>)[^<]*(</string>)',r'\1Xtel\2',t)
 if t2!=t:f.write_text(t2);n+=1
print('APPNAME_FIXED',n)
for _s in ['patch_dialogs_title.py','gen_vectors.py','gen_icons.py','patch_splash_v21.py','patch_wordmark_v4.py']:
 print('==',_s)
 subprocess.run([sys.executable,'xtel/patches/'+_s],check=True)
import pathlib as _gP, re as _gRe
_gA=list(_gP.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if _gA:
 _gT=_gA[0].read_text()
 if _gRe.search(r'titleTextView\[[^\]]+\]\.getTypeface\s*\(',_gT):
  raise SystemExit('GUARD_FAIL: getTypeface')
print('GUARD_ACTIONBAR_OK')
print('APPLY_ALL_DONE')
import subprocess, sys
subprocess.run([sys.executable, 'xtel/patches/diag_m21.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/patch_dialogs_ghost.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/patch_dialogs_ghost_v2.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/patch_ghost_eyes.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/diag_m22.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/diag_tab.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/patch_capsule_tabs.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/patch_font_diag.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/diag_dialogfilter.py'], check=True)
