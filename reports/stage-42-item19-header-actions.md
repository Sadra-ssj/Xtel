# stage-42 — Item 19: Add to Folder + Go to first message

**Date:** 2026-12-05  
**Commits:** `2af01bc` (helper), `9abc950` (bootstrap wiring)

## Done

### New file
- `patch_files/files/XtelChatHeaderActions.java`
  - `openAddToFolder(host, account, dialogId)` — dialog listing non-default folders; adds dialog id to `filter.alwaysShow`, removes from `neverShow`, posts `dialogFiltersUpdated` / `dialogsNeedReload`
  - `goToFirstMessage(chat)` — picks the lowest positive message id already in `chat.messages` and scrolls via `scrollToMessageId` / `scrollToMessage` fallbacks

### Menu wiring (injected by bootstrap into assembled apply_patches)
- Constants `xtel_add_to_folder = 83`, `xtel_go_to_first = 84` next to existing favorites id 82
- Header sub-items for both actions when `dialog_id != 0` and not saved-messages mode
- Click handlers call the helper class
- Strings: `XtelAddToFolder`, `XtelGoToFirstMessage`, `XtelNoMessagesYet`, `XtelLoadingHistory`

### Already present (unchanged)
- Add/Remove Favorites (`xtel_toggle_favorite` + `XtelChatFolders.toggleFavorite`)
- Recent Actions / Add Members from stage-29

## Known limits
- Add to Folder does not create a new folder; only existing non-default filters
- Server-side filter persistence uses `markFilterAsUpdated` when present; otherwise session-local membership
- Go to first message only scrolls within already-loaded history (does not page the entire cloud history in one step)
- Drawable ids `msg_folders` / `msg_go_up` must exist in the pinned Telegram tree; if a tree renames them the next green build will show the failure

## Next
- Owner visual on next APK after run `47577206149` finishes and a follow-up release run includes stage-42
- Folder title beside Xtel while stories collapsed
- Item 1 icon variants
