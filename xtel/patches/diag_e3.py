import pathlib,re
R=pathlib.Path('TMessagesProj/src/main')
def pr(*a):print(*a)
pr('===SPLASH_DIAG_START===')
for f in sorted(R.glob('res/values*/styles.xml')):
 try:t=f.read_text(errors='ignore')
 except:continue
 for i,l in enumerate(t.splitlines(),1):
  if re.search(r'windowSplashScreen|windowBackground|Theme\.TMessages\.Start|ic_logo|splash',l,re.I):pr(f'{f}:{i}:{l[:180]}')
pr('--- manifest')
for f in [pathlib.Path('TMessagesProj/src/main/AndroidManifest.xml'),pathlib.Path('TMessagesProj_App/src/main/AndroidManifest.xml')]:
 if f.exists():
  for i,l in enumerate(f.read_text(errors='ignore').splitlines(),1):
   if re.search(r'android:theme|android:icon|android:roundIcon|LaunchActivity',l):pr(f'{f}:{i}:{l[:180]}')
pr('--- LaunchActivity')
f=pathlib.Path('TMessagesProj/src/main/java/org/telegram/ui/LaunchActivity.java')
if f.exists():
 for i,l in enumerate(f.read_text(errors='ignore').splitlines(),1):
  if re.search(r'setTheme|Theme_TMessages_Start|Theme\.TMessages\.Start|windowSplash',l):pr(f'{i}:{l[:180]}')
pr('===SPLASH_DIAG_END===')
pr('===STORY_DIAG2_START===')
d=pathlib.Path('TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java')
L=d.read_text(errors='ignore').splitlines()
for i,l in enumerate(L,1):
 if 'hasStories' in l:pr(f'{i}:{l[:200]}')
pr('--- assignments')
for i,l in enumerate(L,1):
 if re.search(r'hasStories\s*=',l):pr(f'{i}:{l[:200]}')
pr('--- block 5060-5165')
for i in range(5060,min(5166,len(L))):pr(f'{i}:{L[i-1][:200]}')
pr('--- block 3280-3310')
for i in range(3280,min(3311,len(L))):pr(f'{i}:{L[i-1][:200]}')
pr('--- avatar/custom')
for i,l in enumerate(L,1):
 if re.search(r'setCustomView|setTitleOverlay|avatarContainer',l):pr(f'{i}:{l[:200]}')
pr('===STORY_DIAG2_END===')
print('DIAG_E3_OK')
