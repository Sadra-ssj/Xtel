import pathlib as P,re,urllib.request,time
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
da=list(R('TMessagesProj/src/main/java').rglob('DialogsActivity.java'))
if da:
 f=da[0];t=f.read_text()
 t2=re.sub(r'actionBar\.setTitle\((?:getString|LocaleController\.getString)\(R\.string\.AppName\), statusDrawable\);','__XTEL_APPNAME__',t)
 if '__XTEL_APPNAME__' not in t2:print('APPNAME_ANCHOR_MISSING')
 t2=re.sub(r'(actionBar\.setTitle\([^;]*\);)',r'\1 actionBar.setTitleTypeface(null);',t2)
 rep='actionBar.setTitle("Xtel", statusDrawable); try{actionBar.setTitleTypeface(androidx.core.content.res.ResourcesCompat.getFont(org.telegram.messenger.ApplicationLoader.applicationContext, org.telegram.messenger.R.font.special_elite));}catch(Throwable ignored){}'
 t2=t2.replace('__XTEL_APPNAME__',rep)
 if t2!=t:f.write_text(t2);print('DIALOGS_PATCHED',1)
 else:print('DIALOGS_PATCHED',0)
ab=list(R('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if ab:
 f=ab[0];t=f.read_text()
 if 'setTitleTypeface' not in t:
  m=re.search(r'public void setTitle\s*\(',t)
  if m:
   meth='public void setTitleTypeface(android.graphics.Typeface tf){if(titleTextView[0]!=null){titleTextView[0].setTypeface(tf);if(tf!=null){android.text.SpannableString ss=new android.text.SpannableString("Xtel");ss.setSpan(new android.text.style.RelativeSizeSpan(0.5f),1,4,android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);titleTextView[0].setText(ss);}}if(titleTextView[1]!=null){titleTextView[1].setTypeface(tf);if(tf!=null){android.text.SpannableString ss=new android.text.SpannableString("Xtel");ss.setSpan(new android.text.style.RelativeSizeSpan(0.5f),1,4,android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);titleTextView[1].setText(ss);}}}\n'
   t=t[:m.start()]+meth+t[m.start():];f.write_text(t);print('ACTIONBAR_OK',1)
  else:print('ACTIONBAR_MISS',1)
 else:print('ACTIONBAR_OK',0)
