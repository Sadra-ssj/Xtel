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
ab=list(R('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if ab:
 f=ab[0];t=f.read_text()
 if 'applyXtelTitleTypeface' not in t:
  helper='''
    private android.graphics.Typeface xtelDefaultTitleTypeface = android.graphics.Typeface.DEFAULT_BOLD;
    private android.graphics.Typeface xtelWordmarkTypeface;
    private boolean xtelWordmarkInit;
    private void applyXtelTitleTypeface(CharSequence xtelTitle) {
        boolean xtelIsXtel = xtelTitle != null && "Xtel".contentEquals(xtelTitle.toString().trim());
        if (xtelIsXtel && !xtelWordmarkInit) {
            xtelWordmarkInit = true;
            try {
                xtelWordmarkTypeface = androidx.core.content.res.ResourcesCompat.getFont(
                    org.telegram.messenger.ApplicationLoader.applicationContext,
                    org.telegram.messenger.R.font.special_elite);
            } catch (Throwable xtelErr) { xtelWordmarkTypeface = null; }
        }
        for (int xtelI = 0; xtelI < 2; xtelI++) {
            if (titleTextView[xtelI] == null) continue;
            if (xtelIsXtel) {
                titleTextView[xtelI].setTag("xtel_wordmark");
                titleTextView[xtelI].setTypeface(xtelWordmarkTypeface != null ? xtelWordmarkTypeface : xtelDefaultTitleTypeface);
                final org.telegram.ui.ActionBar.SimpleTextView xtelTv = titleTextView[xtelI];
                xtelTv.post(new Runnable() {
                    @Override public void run() {
                        if ("xtel_wordmark".equals(xtelTv.getTag())) {
                            android.text.SpannableString xtelSs = new android.text.SpannableString("Xtel");
                            xtelSs.setSpan(new android.text.style.RelativeSizeSpan(0.52f), 1, 4, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                            xtelTv.setText(xtelSs);
                        }
                    }
                });
            } else {
                titleTextView[xtelI].setTag(null);
                titleTextView[xtelI].setTypeface(xtelDefaultTitleTypeface);
            }
        }
    }
'''
  t2=re.sub(r'(public\s+void\s+setTitle\s*\([^)]*CharSequence\s+(\w+)[^)]*\)\s*\{)',lambda m:m.group(1)+' applyXtelTitleTypeface('+m.group(2)+');',t)
  idx=t2.find('public void setTitle(')
  if idx!=-1 and 'applyXtelTitleTypeface' in t2:
   f.write_text(t2[:idx]+helper+'\n    '+t2[idx:]);print('ACTIONBAR_CENTRAL_OK',1)
  else:print('ACTIONBAR_CENTRAL_FAIL',1)
 else:print('ACTIONBAR_CENTRAL_OK',0)
import subprocess, sys
for _s in ['patch_dialogs_title.py','gen_vectors.py','gen_icons.py','patch_wordmark.py','patch_wordmark_v3.py']:
    print('==',_s)
    subprocess.run([sys.executable,'xtel/patches/'+_s],check=True)
subprocess.run([sys.executable,'xtel/patches/diag_e3.py'],check=True)
subprocess.run([sys.executable,'xtel/patches/patch_splash_v21.py'],check=True)
import pathlib as _gP, re as _gRe
_gA = list(_gP.Path('TMessagesProj/src/main/java').rglob('ActionBar.java'))
if _gA:
    _gT = _gA[0].read_text()
    for _gPat in [r'titleTextView\[[^\]]+\]\.getTypeface\s*\(']:
        if _gRe.search(_gPat, _gT):
            raise SystemExit(f'GUARD_FAIL: {_gPat}')
print('GUARD_ACTIONBAR_OK')
import subprocess, sys
subprocess.run([sys.executable, 'xtel/patches/diag_e8.py'], check=True)
subprocess.run([sys.executable, 'xtel/patches/patch_wordmark_v4.py'], check=True)
