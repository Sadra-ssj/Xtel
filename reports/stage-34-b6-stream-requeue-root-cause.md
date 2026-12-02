# Stage 34 — B6 streaming requeue root-cause investigation

Date: 2026-12-02

## Additional source findings

1. In `MediaController.playMessage()`, non-streaming playback sets `downloadingCurrentMessage = true`; the `canStream` branch sets it to `false`. Therefore, `cleanupPlayer()`'s conditional cancellation is not the normal cancellation path for a streamed video.
2. `FileLoader.cancelLoadFile(document)` cancels the current shared `FileLoadOperation`.
3. The active `FileStreamLoadOperation.read()` method calls `FileLoader.loadStreamFile(...)` again when no bytes are currently available at the read offset. Cancelling the shared operation while leaving the stream open can therefore cause the next read to create/join another operation.
4. `FileStreamLoadOperation.close()` removes the stream listener, closes its file handle, clears the active stream registration and marks the stream closed. It does not itself cancel the shared file operation.

## Candidate, not yet applied

When the user explicitly presses the video download cancel control during active playback, stopping the active player closes the stream; then cancelling the document load and preserving `loadingCancelled = true` should prevent the stream reader from requeueing it. This candidate also stops playback, so it must not be treated as final until device behavior is confirmed.

## Verification gate

- Static call-path investigation: complete.
- Device reproduction of the original auto-resume: pending.
- UX decision on whether cancel should stop playback: pending.
- Source patch and APK: not applied / pending device confirmation.
