# Stage 30 — Avatar Share / Copy / Direct Share

Date: 2026-12-02

## Implemented in the tracked patcher

- A tap inside the avatar image area of a normal chat-list row is intercepted separately from the row tap.
- The avatar gesture is disabled in dialog-selection mode and excluded for topic/story-share cells.
- The story touch handler is skipped while an avatar tap is in progress, preventing the same tap from opening a story as well.
- A default delegate callback keeps other DialogCell delegate implementations source-compatible; the chat-list adapter forwards the event to DialogsActivity.
- The popup offers Share, Copy and Direct Share.
  - Share opens the Android Sharesheet with the contact/chat title and a public t.me link when available.
  - Copy copies the best available public link, phone number or Telegram deep link.
  - Direct Share starts the implicit text-share intent so Android can resolve direct-share targets; if no direct target handles it, the chooser is used as fallback.
- No changes were made to Telegram's existing long-press menu.

## Verification state

- Patcher implementation committed.
- Exact touch/delegate insertion anchors reviewed against upstream Telegram Android baseline `378037ad3c81fe838d8e16fbf3af0b4b58e9f0df`.
- Compile, row-tap regression, story-tap regression and Android Sharesheet behavior are **not yet verified**. Keep item 24 partial until CI and device testing.
