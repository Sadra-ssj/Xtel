# Stage 29 — Gold, Bronze and Purple launcher icon themes

Date: 2026-12-02

## Implemented in the tracked patcher

- Added Gold, Bronze and Purple entries to `LauncherIconController.LauncherIcon`; each is a normal, non-premium option.
- Added three labels to `strings.xml`.
- Added three disabled launcher aliases with matching `icon` and `roundIcon` resources.
- Added three gradient backgrounds and adaptive launcher icons. The existing Xtel foreground and monochrome glyph are reused; only the background palette changes.
- Added legacy layer-list fallbacks for both regular and round icons on pre-Android 8 devices.
- The release workflow now regenerates `Xtel-patch.zip` from `patch_files/` before applying patches, so these changes are included without manually committing a binary ZIP.

## Verification state

- Patcher source committed.
- Exact upstream insertion anchors reviewed against Telegram Android baseline `378037ad3c81fe838d8e16fbf3af0b4b58e9f0df`.
- Compile/resource merge and on-device icon switching are **not yet verified**. Keep checklist item 23 partial until the next CI run and a device check.
