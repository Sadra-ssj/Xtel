import pathlib
p=pathlib.Path('TMessagesProj/src/main/res/values/colors.xml')
t=p.read_text()
if 'xtel_pink' not in t:
 t=t.replace('</resources>','    <color name="xtel_pink">#E91E78</color>\n</resources>')
 p.write_text(t);print('colors_added',True)
else:print('colors_added',False)
