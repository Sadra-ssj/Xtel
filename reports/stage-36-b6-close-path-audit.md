# Stage 36 — B6 stream cancellation: close-path requeue audit

Date: 2026-12-02

## Scope and source baseline

Inspected the exact upstream source revision used by the Xtel patch workflow:
`TelegramMessenger/Telegram-Android` commit `378037ad3c81fe838d8e16fbf3af0b4b58e9f0df`.

Files reviewed:
- `FileStreamLoadOperation.java`
- `FileLoadOperation.java`
- `FileLoader.java`
- Prior audit of `ChatMessageCell.didPressButton()` and `MediaController.playMessage()`

## Confirmed source-level findings

1. `FileStreamLoadOperation.read()` enters this loop:
   `while ((availableLength == 0 && opened) || file == null)`.
   When no bytes are available, it calls `FileLoader.loadStreamFile(...)` again and can replace its current `loadOperation`.
2. `FileStreamLoadOperation.close()` sets `opened = false`, closes the file and sets `file = null`. Because the loop condition has an independent `|| file == null`, a concurrent/subsequent read can still enter the loop after close and reach the requeue call. The later `if (!opened) return 0` is after that loop and therefore does not guard the requeue.
3. `FileLoadOperation.removeStreamListener()` removes the listener asynchronously on `stageQueue`. The existing `cancelAfterNoStreamListeners` pause/cancel runnable is present but its scheduling in `removeStreamListener()` is commented out. Removing a stream listener alone therefore does not currently guarantee cancellation of the shared download.
4. `FileLoadOperation.cancel()` transitions to `stateCancelling` and cancels requests, but an open stream reader can independently call `loadStreamFile()` and obtain/rejoin an operation.
5. The earlier audit established that the normal streamed-video path sets `downloadingCurrentMessage = false`; the UI cancel path's `loadingCancelled` flag does not by itself mark the active `FileStreamLoadOperation` as explicitly cancelled.

## Candidate direction (not applied)

A narrow guard around the read loop could make stream closure terminal for that read, for example requiring `opened` for the loop rather than allowing `file == null` to bypass it. This addresses the close/read race but does not alone define the desired UX for cancelling a download while playback is active.

The remaining design decision is whether the cancel action should:
- stop playback and close the stream before cancelling the shared operation; or
- keep playback alive only while already-buffered bytes remain, while marking the stream as user-cancelled so it cannot enqueue further network work.

Neither behavior has been device-reproduced or validated. No source patch was applied.

## Verification and remaining gate

- Exact upstream source inspection: complete.
- Requeue path after stream close: confirmed by source control flow.
- Shared-operation/listener cancellation behavior: inspected.
- Patch, compile and device verification: not performed for B6.
- B6 remains open until the cancel interaction is reproduced on a device and the intended playback behavior is confirmed.
