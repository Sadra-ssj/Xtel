# Xtel Architecture

## Executor constraint
Grok cannot read/edit large files (Theme.java 593KB, styles.xml ~50KB, DialogsActivity 718KB). All edits to large files happen via build-time patch scripts under xtel/patches/*.py executed by CI before Build APK.

## Patch infra (xtel/patches/)
- apply_all.py: orchestrates the 4 scripts below
- fetch_font.py: downloads Special Elite TTF from Google Fonts (Apache 2.0) into res/font/
- patch_styles.py: replaces ActionBar blue (ff527da3) -> #E91E78 in styles.xml
- patch_colors.py: adds <color name="xtel_pink">#E91E78</color> to colors.xml
- scan_theme.py: scans Theme.java 0xff hex literals, writes blue-dominant colors to scan-report.json (diagnostic for M1.2)

apply_all.py prints scan-report.json between "=== SCAN REPORT ===" and "=== END SCAN ===" markers in CI step log.

## Workflow integration
Step "Xtel patches" runs `python3 xtel/patches/apply_all.py` before Build APK. Paths filter includes xtel/** so patch script changes trigger CI.

## Known blue values (for M1.2 to map)
Populated from scan-report.json in next build.

## Constraints
Grok API content push limit: ~5KB per file. Workflow file stays under 5KB.
