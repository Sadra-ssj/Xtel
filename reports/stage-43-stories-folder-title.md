# stage-43 — Folder name next to Xtel while stories collapsed

**Date:** 2026-12-06  
**Commits:** `0e12cff` (first cut), `337182c` (public setter)

## Problem
Owner report: with stories present behind the wordmark, selecting a folder did not show the folder name next to "Xtel". Expanding the stories strip made the name appear.

## Cause
`updateXtelFolderTitle()` only updated `actionBar`. While the stories cell is the visible title surface, `DialogStoriesCell` kept painting its own `currentTitle` (often null / "Stories" when collapsed).

## Fix
1. `DialogStoriesCell.setXtelForcedTitle(CharSequence)` stores an override and paints it when no connection overlay is active.
2. Title paint paths prefer `xtelForcedTitle` over `currentTitle`.
3. `DialogsActivity.updateXtelFolderTitle()` sets the same composed brand+folder title on the action bar **and** on `dialogStoriesCell`.

## Included from prior stages in the same bootstrap
- stage-41/41b: Ghost glyph, folder strip sizes, compact overflow switches
- stage-42: Add to Folder + Go to first message (compile-safe)

## Verification
- Android compile only via Actions
- Visual: owner on next APK — select a non-default folder with stories collapsed and confirm the small folder name sits next to Xtel
