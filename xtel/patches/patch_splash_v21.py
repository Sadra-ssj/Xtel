import pathlib as P, re
R = P.Path('TMessagesProj/src/main/res')
d = R/'drawable'; d.mkdir(parents=True, exist_ok=True)
def pb(m):
    b = m.group(0)
    b = re.sub(r'(<item name="android:windowBackground">)[^<]*(</item>)', r'\1@drawable/xtel_splash\2', b, count=1)
    b = re.sub(r'(<item name="android:windowSplashScreenAnimatedIcon">)[^<]*(</item>)', r'\1@drawable/ic_xtel_fg\2', b)
    b = re.sub(r'(<item name="android:windowSplashScreenBackground">)[^<]*(</item>)', r'\1#E91E78\2', b)
    return b
for sf in [R/'values/styles.xml', R/'values-v21/styles.xml', R/'values-v31/styles.xml', R/'values-night/styles.xml', R/'values-night-v31/styles.xml']:
    if not sf.exists(): print('SKIP', sf.name); continue
    t = sf.read_text()
    t2 = re.sub(r'<style name="Theme\.TMessages\.Start"[^>]*>.*?</style>', pb, t, flags=re.S)
    if t2 != t: sf.write_text(t2); print('STYLES_OK', sf.name)
    else: print('STYLES_NOCHANGE', sf.name)
print('SPLASH_V21_OK')
