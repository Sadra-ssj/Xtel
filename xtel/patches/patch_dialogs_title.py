import pathlib, re
D = [x for x in pathlib.Path('TMessagesProj/src/main/java').rglob('DialogsActivity.java') if 'ui/DialogsActivity.java' in str(x)]
if D:
    f = D[0]; t = f.read_text(); o = t
    t = re.sub(r'actionBar\.setTitle\(\s*getString\(\s*R\.string\.AppName\s*\)\s*,\s*statusDrawable\s*\)', 'actionBar.setTitle("Xtel", statusDrawable)', t)
    t = re.sub(r'actionBar\.setTitle\(\s*getString\(\s*R\.string\.AppNameBeta\s*\)\s*,\s*statusDrawable\s*\)', 'actionBar.setTitle("Xtel", statusDrawable)', t)
    if t != o:
        f.write_text(t); print('DIALOGS_TITLE_OK')
    else: print('DIALOGS_TITLE_MISS')
else: print('DIALOGS_TITLE_NOFILE')
