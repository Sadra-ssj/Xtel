# Stage 38 — B6 cancellation integration map

Date: 2026-12-02

## Scope

Followed the active media-stream path in upstream baseline `TelegramMessenger/Telegram-Android` commit `378037ad3c81fe838d8e16fbf3af0b4b58e9f0df`, beyond the isolated `FileStreamLoadOperation` implementation.

Files inspected:
- `ChatMessageCell.java`
- `FileStreamLoadOperation.java`
- `FileLoadOperation.java`
- `FileLoader.java`
- `secretmedia/ExtendedDefaultDataSource.java`
- `messenger/video/VideoPlayerHolderBase.java`
- `ui/Stories/StoryViewer.java`
- `ui/Stories/recorder/StoryCaptions.java`

## Confirmed integration path

1. A `tg:` media URI is routed by `ExtendedDefaultDataSource` to a `FileStreamLoadOperation`; its `close()` delegates to that DataSource.
2. `FileStreamLoadOperation.open()` registers itself in `allStreams` and joins/creates the shared `FileLoadOperation`. `close()` removes itself from `allStreams`, removes its stream listener, closes its `RandomAccessFile`, marks `opened=false`, and wakes a pending read latch.
3. When `FileLoader.loadFileInternal()` creates a new operation with no explicit stream, it attaches `FileStreamLoadOperation.allStreams.get(documentId)` if one is active. Thus an active stream can rejoin a newly created shared operation.
4. The chat-cell cancel action for video/document sets `currentMessageObject.loadingCancelled=true` and calls `FileLoader.cancelLoadFile(documentAttach)`; it does not mark or close the active `FileStreamLoadOperation`.
5. `FileLoader.cancelLoadFile()` removes the shared operation from the loader queue asynchronously. It does not signal a terminal-cancel state to the stream object.
6. On a later ExoPlayer read, the stream's loop can call `loadStreamFile()` again. The loop's `|| file == null` branch permits entry after `close()` sets `opened=false` and `file=null`; this confirms a close/read requeue race. If the stream is still open during explicit chat-cell cancellation, the same read path can rejoin/recreate the shared operation.
7. `FileLoadOperation.removeStreamListener()` posts listener removal to `stageQueue`; the code that would schedule `cancelAfterNoStreamListeners` is commented out. The currently active no-listener cancellation policy is therefore not enabled.
8. `VideoPlayerHolderBase.release()` releases the player and then calls `cancelLoadFile(document)`; this is a separate lifecycle path from the chat-cell download-cancel button.

## Fix boundary

The defect cannot be fixed reliably by changing only `ChatMessageCell.loadingCancelled`: that flag is not visible to the DataSource read loop. Nor is it sufficient to close the stream from the UI thread without controlling the concurrent ExoPlayer read and shared-operation lifecycle.

A safe implementation needs an explicit stream-cancel contract and ordering across:
- the user cancel action;
- active DataSource/player ownership;
- in-flight read/latch wake-up;
- shared `FileLoadOperation` cancellation;
- suppression of any subsequent `loadStreamFile()` requeue.

The product behavior must also be explicit: stop playback immediately, or permit already-buffered playback and stop only when the buffer is exhausted. These are observably different outcomes.

## Status

- Source-level call graph and cancellation boundary: complete.
- Candidate code patch: deliberately not applied; current evidence does not justify choosing the playback behavior or introducing cross-thread DataSource closure.
- Build/device validation: pending.
- B6 remains open.
