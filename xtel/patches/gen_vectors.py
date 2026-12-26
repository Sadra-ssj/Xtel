import pathlib as P,re
R=P.Path('TMessagesProj/src/main/res')
p=R/'mipmap-anydpi-v26';p.mkdir(parents=True,exist_ok=True)
ad='<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/xtel_pink"/><foreground android:drawable="@drawable/ic_xtel_fg"/></adaptive-icon>\n'
(p/'ic_launcher.xml').write_text(ad);(p/'ic_launcher_round.xml').write_text(ad)
d=R/'drawable';d.mkdir(parents=True,exist_ok=True)
(d/'ic_xtel_fg.xml').write_text('<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="140dp" android:height="140dp" android:viewportWidth="108" android:viewportHeight="108"><path android:fillColor="#FFFFFF" android:pathData="M24,22L53,44L53,54ZM84,22L55,44L55,54ZM24,86L53,64L53,54ZM84,86L55,64L55,54Z"/></vector>\n')
(d/'xtel_splash.xml').write_text('<?xml version="1.0" encoding="utf-8"?>\n<layer-list xmlns:android="http://schemas.android.com/apk/res/android"><item android:drawable="@color/xtel_pink"/><item android:gravity="center" android:drawable="@drawable/ic_xtel_fg"/></layer-list>\n')
gh='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="32dp" android:height="32dp" android:viewportWidth="108" android:viewportHeight="108"><path android:fillColor="#FFFFFF" android:pathData="M54,20C38,20 30,32 30,48L26,78C25,84 30,86 34,82L40,88C44,92 48,88 50,84L58,84C60,88 64,92 68,88L74,82C78,86 83,84 82,78L78,48C78,32 70,20 54,20Z"/><path android:fillColor="#EYE" android:pathData="M44,40m-6,0a6,6 0,1 0,12,0a6,6 0,1 0,-12,0M64,40m-6,0a6,6 0,1 0,12,0a6,6 0,1 0,-12,0"/></vector>\n'
(d/'xtel_ghost_on.xml').write_text(gh.replace('#EYE','#E91E78'))
(d/'xtel_ghost_off.xml').write_text(gh.replace('#EYE','#111111'))
st=R/'values/styles.xml';t=st.read_text()
t2=re.sub(r'(<style name="Theme\.TMessages\.Start"[^>]*>.*?<item name="android:windowBackground">)[^<]*(</item>)',r'\1@drawable/xtel_splash\2',t,flags=re.S)
if t2!=t:st.write_text(t2);print('STYLES_SPLASH_OK',1)
else:print('STYLES_SPLASH_OK',0)
assert (R/'drawable/xtel_splash.xml').read_text().find('@drawable/ic_xtel_fg')>0,'splash ref missing'
assert (R/'mipmap-anydpi-v26/ic_launcher.xml').read_text().find('@color/xtel_pink')>0,'adaptive ref missing'
print('VECTORS_OK')
