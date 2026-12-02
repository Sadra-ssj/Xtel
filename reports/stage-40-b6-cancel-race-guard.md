# Stage 40 — B6 cancellation scheduling race guard

Date: 2026-12-02

## Scope

Hardened the Stage 39 buffered-playback cancellation patch against a read/cancel interleaving.

## Change

- Added a per-stream cancellation lock.
- The read thread now creates its latch and calls FileLoader.loadStreamFile() while holding that lock, only after checking that cancellation has not been requested.
- The cancel path takes the same lock before snapshotting the contiguous downloaded range, setting the terminal boundary, and waking a pending read.
- This closes the race where a read could pass the cancellation check, then create a new load request after the user had already canceled.
- The previous behavior remains: playback can consume only the contiguous bytes captured at cancel time, then returns end-of-input; the DataSource is not closed from the UI thread.

## Verification

- The change is guarded by exact-match patch operations against upstream commit 378037ad3c81fe838d8e16fbf3af0b4b58e9f0df.
- CI patch application, Java compilation for both ABIs, and device-level streaming tests remain required. The Stage 39 build was still running when this race was identified, so it is superseded by this guarded patch.
