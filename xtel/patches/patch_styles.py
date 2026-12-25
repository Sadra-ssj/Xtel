import pathlib,re
p=pathlib.Path('TMessagesProj/src/main/res/values/styles.xml')
t=p.read_text();orig=t
t=re.sub(r'#?ff527da3','#E91E78',t,flags=re.I)
t=re.sub(r'#527da3','#E91E78',t,flags=re.I)
p.write_text(t);print('styles_changed',t!=orig,'hits',len(re.findall(r'527da3',orig,re.I)))
