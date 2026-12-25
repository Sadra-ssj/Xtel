import urllib.request,hashlib,pathlib,time
URL='https://github.com/google/fonts/raw/main/apache/specialelite/SpecialElite-Regular.ttf'
p=pathlib.Path('TMessagesProj/src/main/res/font');p.mkdir(parents=True,exist_ok=True)
d=None
for i in range(3):
 try:d=urllib.request.urlopen(URL,timeout=60).read();break
 except Exception as e:print('try',i,e);time.sleep(3)
if not d:raise SystemExit('font_dl_failed')
(p/'special_elite.ttf').write_bytes(d)
print('font_ok',len(d),hashlib.sha256(d).hexdigest())
