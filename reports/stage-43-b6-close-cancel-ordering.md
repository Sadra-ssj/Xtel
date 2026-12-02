# Stage 43 — B6 close/cancel ordering

Date: 2026-12-02

## Scope

Finalized the close/cancel synchronization after the Stage 42 all-requeue-path audit.

## Changes

- DataSource close now marks the stream closed under the same lock used by read scheduling before closing its file handle or removing listeners.
- Read-side scheduling and file-missing recovery both check that the stream is still open while holding the lock; a close racing with a read cannot queue another load.
- The cancellation entry point ignores an already-closed stream, while FileLoader cancellation still runs from the UI cancel action.
- Added a null guard around the stream lookup in ChatMessageCell so the existing FileLoader cancel call remains safe if the attachment is absent.

## Verification

- Stage 42 exact-match patch validation passed on a fresh upstream clone, including ALL PATCHES APPLIED and XML resource validation.
- This stage requires a fresh patch-validation run and both ABI release builds. Device playback/cancel testing remains required before B6 can be marked complete.
