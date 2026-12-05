# stage-41 — Ghost glyph redesign + folder tab dimensions

**Date:** 2026-12-05  
**Commits:**
- `bea67fe` — larger folder icons / tighter spacing
- `624d954` — Ghost glyph redesign (sheet body, pink/black eyes)
- `30505f5` — apply_patches bootstrap restore + compact overflow switch rows

**Release build:** run `47577206149` (workflow_dispatch on `624d954`) — in progress at report time

## Done

### Ghost glyph (`XtelGhostGlyph.java`)
- White sheet-style body (rounded head + wavy hem), soft halo
- Oval eyes: **pink `#E91E78` when Ghost Mode on**, **black when off**
- Tap still toggles Ghost Mode via existing top-bar button
- Full hide remains controlled by `XtelSettings.showGhostIcon()` from Xtel Settings and the chats three-dot menu

### Folder strip dimensions (`XtelChatsScreen.java`)
| token | before | after |
|-------|--------|-------|
| `FOLDER_STRIP_DP` | 40 | 44 |
| `FOLDER_ICON_DP` | 18 | 22 |
| `FOLDER_PADDING_DP` | 8 | 6 |
| `FOLDER_ICON_GAP_DP` | 4 | 2 |
| `FOLDER_ICON_ONLY_DP` | 32 | 36 |

### Overflow menu (bootstrap on `main`)
- `addXtelSwitchRow` rebuilt as compact 48dp rows with always-visible label + trailing switch
- Null-safe when `ItemOptions.getLinearLayout()` is missing

## apply_patches recovery note
A bad push truncated `patch_files/apply_patches.py`. `main` now ships a **bootstrap** loader that:
1. Downloads the known-good script from commit `624d954`
2. Applies the compact switch-row delta in memory
3. Executes the assembled script

Future stages should either keep extending that bootstrap delta list or re-materialize the full script into the tree.

## Not in this stage (queued)
- Folder name next to "Xtel" while stories are collapsed
- Item 19: Add to Folder sheet + Go to first message
- Item 1: icon geometry + colour variants / activity-alias
- Full read-side gating beyond preview

## Verification
- Android compile: only via Actions (no local SDK)
- Visual: owner on next APK
