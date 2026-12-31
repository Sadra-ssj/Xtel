import pathlib as P
d=P.Path('TMessagesProj/src/main/res/drawable');d.mkdir(parents=True,exist_ok=True)
b='M54,20C38,20 30,32 30,48L26,78C25,84 30,86 34,82L40,88C44,92 48,88 50,84L58,84C60,88 64,92 68,88L74,82C78,86 83,84 82,78L78,48C78,32 70,20 54,20Z'
e='M44,40m-8,0a8,10 0,1 0,16,0a8,10 0,1 0,-16,0M64,40m-8,0a8,10 0,1 0,16,0a8,10 0,1 0,-16,0'
s='M42,33m-2,0a2,2 0,1 0,4,0a2,2 0,1 0,-4,0M62,33m-2,0a2,2 0,1 0,4,0a2,2 0,1 0,-4,0'
def r(c):return '<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="32dp" android:height="32dp" android:viewportWidth="108" android:viewportHeight="108"><path android:fillColor="#FFFFFF" android:pathData="'+b+'"/><path android:fillColor="'+c+'" android:pathData="'+e+'"/><path android:fillColor="#FFFFFF" android:pathData="'+s+'"/></vector>\n'
(d/'xtel_ghost_on.xml').write_text(r('#E91E78'))
(d/'xtel_ghost_off.xml').write_text(r('#111111'))
assert 'a8,10' in (d/'xtel_ghost_on.xml').read_text()
print('GHOST_EYES_OK')
