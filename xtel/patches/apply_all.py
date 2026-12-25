import subprocess,sys,pathlib
for s in ['fetch_font.py','patch_styles.py','patch_colors.py','scan_theme.py']:
 print('==',s);subprocess.run([sys.executable,'xtel/patches/'+s],check=True)
print('=== SCAN REPORT ===')
try:print(pathlib.Path('xtel/patches/scan-report.json').read_text())
except Exception as e:print('NO_REPORT',e)
print('=== END SCAN ===')
