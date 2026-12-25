import pathlib,re,json,urllib.request,time,hashlib
R=pathlib.Path
J=R('TMessagesProj/src/main/java/org/telegram/ui')
S=R('TMessagesProj/src/main/res/values/styles.xml')
p=R('TMessagesProj/src/main/res/font');p.mkdir(parents=True,exist_ok=True)
d=None
for i in range(3):
 try:
  d=urllib.request.urlopen('https://github.com/google/fonts/raw/main/apache/specialelite/SpecialElite-Regular.ttf',timeout=60).read();break
 except Exception as e:print('font_try',i,e);time.sleep(3)
if d:
 (p/'special_elite.ttf').write_bytes(d);print('FONT_OK',len(d),hashlib.sha256(d).hexdigest())
else:print('FONT_FAIL')
c=R('TMessagesProj/src/main/res/values/colors.xml');t=c.read_text()
if 'xtel_pink' not in t:
 t=t.replace('</resources>','    <color name="xtel_pink">#E91E78</color>\n</resources>');c.write_text(t);print('COLORS_ADDED',1)
blue={};styles_blue=set()
for f in J.rglob('*.java'):
 try:t=f.read_text(errors='ignore')
 except:continue
 for h in re.findall(r'0xff([0-9a-fA-F]{6})',t):
  r,g,b=int(h[:2],16),int(h[2:4],16),int(h[4:6],16)
  if b>r+25 and b>g:blue[h.lower()]=blue.get(h.lower(),0)+1
st=S.read_text(errors='ignore')
for h in re.findall(r'#(?:ff)?([0-9a-fA-F]{6})',st):
 r,g,b=int(h[:2],16),int(h[2:4],16),int(h[4:6],16)
 if b>r+25 and b>g:styles_blue.add(h.lower())
print('SCAN_JAVA',len(blue),'SCAN_STYLES',len(styles_blue))
PINK='E91E78';tot=0
for f in J.rglob('*.java'):
 try:t=f.read_text(errors='ignore')
 except:continue
 o=t
 for h in blue:
  t=re.sub(rf'0x[fF]{{2}}{h}','0xff'+PINK,t,flags=re.I)
 if t!=o:f.write_text(t);tot+=1
print('THEME_FILES_CHANGED',tot)
o=st;t=st
for h in styles_blue:
 t=re.sub(rf'#(?:[fF]{{2}})?{h}','#'+PINK,t,flags=re.I)
if t!=o:S.write_text(t);print('STYLES_CHANGED',1)
n=0
for f in R('.').rglob('strings.xml'):
 if '.git' in str(f):continue
 try:t=f.read_text(errors='ignore')
 except:continue
 t2=re.sub(r'(<string name="AppName(?:Beta)?">)[^<]*(</string>)',r'\1Xtel\2',t)
 if t2!=t:f.write_text(t2);n+=1
print('APPNAME_FIXED',n)
cand=list(R('TMessagesProj/src/main/java').rglob('SimpleTextView.java'))
has_st=any('setTypeface' in c.read_text(errors='ignore') for c in cand)
print('SIMPLE_SETFACETYPE',has_st)
if has_st:
 ab=list(R('TMessagesProj/src/main/java').rglob('ActionBar.java'))
 if ab:
  f=ab[0];t=f.read_text()
  if 'setTitleTypeface' not in t:
   m=re.search(r'public void setTitle\(',t)
   if m:
    ins='public void setTitleTypeface(android.graphics.Typeface tf){if(titleTextView[0]!=null)titleTextView[0].setTypeface(tf);if(titleTextView[1]!=null)titleTextView[1].setTypeface(tf);}\n    '
    t=t[:m.start()]+ins+t[m.start():];f.write_text(t);print('ACTIONBAR_PATCHED',1)
 da=list(R('TMessagesProj/src/main/java').rglob('DialogsActivity.java'))
 if da:
  f=da[0];t=f.read_text()
  if 'setTitleTypeface' not in t:
   old='actionBar.setTitle(getString(R.string.AppName), statusDrawable);'
   if old in t:
    new=old+'\n                try{actionBar.setTitleTypeface(androidx.core.content.res.ResourcesCompat.getFont(org.telegram.messenger.ApplicationLoader.applicationContext, R.font.special_elite));}catch(Throwable ignored){}'
    t=t.replace(old,new,1);f.write_text(t);print('DIALOGS_PATCHED',1)
   else:print('DIALOGS_ANCHOR_MISSING')
else:print('FONT_PATCH_SKIPPED')
