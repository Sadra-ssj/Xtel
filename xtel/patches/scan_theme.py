import pathlib,re,json
p=pathlib.Path('TMessagesProj/src/main/java/org/telegram/ui/ActionBar/Theme.java')
t=p.read_text();ms=re.findall(r'0xff([0-9a-fA-F]{6})',t)
seen={}
for h in ms:
 r,g,b=int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)
 if b>r+30 and b>g:seen[h.lower()]=seen.get(h.lower(),0)+1
pathlib.Path('xtel/patches/scan-report.json').write_text(json.dumps(seen,indent=2,sort_keys=True))
print('scan_hits',len(seen),'total',sum(seen.values()))
