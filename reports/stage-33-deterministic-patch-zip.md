# Stage 33 — Deterministic patch ZIP verified

Date: 2026-12-02

## Change and validation

`patch_files/make_zip.py` now writes ZIP entries with a fixed timestamp, stable file attributes and explicit compression settings. Two consecutive archive builds are byte-for-byte identical.

GitHub Actions run `46876313450` passed:
- Python syntax and archive checks.
- Reproducibility check using `cmp` between two consecutive generated ZIPs.
- Upstream clone and full exact-match patch application.
- XML parsing and launcher-alias checks.
- Archive synchronization step.

The committed archive was synchronized by run `46876210595` at `c78dcb1606051cf8191a367ef6effb8de76ef270`. The latest run confirmed the deterministic archive matches that committed file.
