# Stage 27 — B6 video download cancellation audit

Upstream baseline: `TelegramMessenger/Telegram-Android` commit `378037ad3c81fe838d8e16fbf3af0b4b58e9f0df`.

## Confirmed source behavior

- `ChatMessageCell.didPressButton()` handles the primary media action. In the `buttonState == 1` cancellation branch it sets `currentMessageObject.loadingCancelled = true`, calls `FileLoader.cancelLoadFile(documentAttach)` for video/GIF/document/wallpaper media, then returns the cell to the idle state.
- The video overlay cancel icon is wired through the same `buttonState == 1` path when `video == true`.
- `ChatMessageCell.didPressMiniButton()` separately cancels the mini-progress download and sets `loadingCancelled = true`.
- In `ChatMessageCell.updateButtonState()`, the no-active-download path checks `!currentMessageObject.loadingCancelled && autoDownload` before restarting automatic media download. This guard is already present for the general media branch.
- `FileLoader.cancelLoadFile(TLRPC.Document)` removes the pending UI load and posts cancellation to the file-loader queue; the queued `FileLoadOperation` is passed to `queue.cancel(operation)`. This is a real cancellation path, not merely a UI icon change.
- The separate streaming path can request higher-priority loading through `FileLoader.loadFile(... PRIORITY_NORMAL_UP ...)`. A persistent no-resume guarantee therefore cannot be inferred from the ordinary button cancellation path alone.

## Additional streaming-path finding

In `MediaController.playMessage()`, the non-streaming branch sets `downloadingCurrentMessage = true` while it waits for a complete file. When `canStream` is true, execution takes the streaming path and sets that flag to `false`. Consequently, `cleanupPlayer()`'s conditional cancellation (`if (downloadingCurrentMessage)`) is not the cancellation mechanism for an actively streamed video. The chat-cell cancel button separately calls `FileLoader.cancelLoadFile(documentAttach)`, but the player can still own stream requests against the same document. The remaining investigation is therefore whether the player re-requests data after the shared operation is cancelled, and how to suppress only that message's future stream requests without breaking playback.

## Root cause candidate confirmed in the stream reader

`FileStreamLoadOperation.read()` explicitly calls `FileLoader.loadStreamFile(...)` again whenever the current offset has no downloaded bytes. Therefore, cancelling the shared `FileLoadOperation` while the ExoPlayer stream remains open is not durable: the next read can create/join a new operation. `FileStreamLoadOperation.close()` only removes the stream listener and closes its file handle, but it marks the stream closed; subsequent reads no longer re-enter the load loop.

A narrow candidate fix is to stop the active video player/close its stream when the user presses the video-download cancel control, then cancel the document load and retain `loadingCancelled = true`. This would stop playback at cancellation, so it must be checked against the intended UX on a real device before it is committed as the final B6 behavior.

## Implementation gate

No speculative source patch is applied in this stage. The remaining failure mode must be reproduced on-device: start a streamed video, cancel from the video overlay while the stream is active, then observe whether a subsequent progress callback, cell rebind, player request, or autoplay path starts the same file again. The patch must block only the cancelled media request and must not disable playback or downloads for unrelated messages. Reproduction is required before changing the shared streaming/file-loader path.

## Verification

- Static source audit: complete.
- Device reproduction: pending.
- Functional patch: not yet applied.
- APK verification: pending.
