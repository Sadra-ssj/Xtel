# Stage 39 — B6 buffered-playback cancellation

Date: 2026-12-02

## User-visible behavior confirmed

The user selected the buffered-playback behavior: after tapping Cancel during video streaming, playback continues from data already buffered/downloaded; when that data is exhausted, playback reaches end-of-input. The canceled download must not silently restart or request further network chunks.

## Implementation

- Added a stream-level cancellation signal keyed by document ID and invoked it from the video/document cancel branch before FileLoader.cancelLoadFile().
- At cancellation time, snapshot the contiguous downloaded byte range from the current stream offset using FileLoadOperation.getDownloadedLengthFromOffset(). This is the hard end boundary for playback after cancellation.
- Wake a read blocked on its data latch. Subsequent reads are limited to the snapshotted boundary and return C.RESULT_END_OF_INPUT when it is exhausted; the canceled read path does not call loadStreamFile() again.
- Tightened the stream read-loop condition from (availableLength == 0 && opened) || file == null to opened && (availableLength == 0 || file == null), so a read racing with DataSource close cannot re-enter the loading loop after close.
- Kept DataSource/player ownership intact during cancellation; the UI action does not close ExoPlayer's active DataSource from the UI thread.

## Verification boundary

- Exact patch anchors were checked against upstream commit 378037ad3c81fe838d8e16fbf3af0b4b58e9f0df.
- This stage is not complete until the patch is applied to a fresh checkout, Java syntax/resource validation and both ABI release builds pass, and the streaming cancel scenario is tested on a device.
- Device test must confirm: playback continues through the pre-cancel buffer; no new network requests occur; playback stops at the buffer boundary; closing/reopening the player remains functional; a later explicit download action can start a fresh download.

## Status

Implementation patch added. CI and device verification pending; B6 remains open.
