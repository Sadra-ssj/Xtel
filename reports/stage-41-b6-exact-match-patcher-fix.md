# Stage 41 — B6 exact-match patcher correction

Date: 2026-12-02

## Cause of the previous CI failure

Stage 39's first patch validation exposed a patcher-string escaping error: the new exact-match anchors encoded the newline as a literal backslash-plus-n instead of a newline. The failure occurred before any B6 source edit was applied. Stage 40 added the read/cancel synchronization design, but inherited the same malformed anchor encoding.

## Correction and implementation

- Rebuilt the B6 patch section so Python string literals contain the correct newline escapes and exact-match guards can match the upstream source.
- Retained the per-stream cancel lock. The read thread now creates its latch and calls loadStreamFile() under the same lock used by cancelDownload(), preventing a read/cancel interleaving from requeueing the download after cancellation.
- Made the stream-open flag, read offset, operation reference, and latch visible across the participating threads.
- The cancellation snapshot still limits playback to the contiguous downloaded bytes available at the instant of cancellation; after that boundary, read returns end-of-input.
- Kept the close/read loop guard so a closed stream cannot be re-entered merely because its file handle is null.

## Verification

The previous CI failure was an exact-match patcher error, not a Java compile result. Stage 41 now triggers fresh patch validation and both ABI release builds. B6 remains open until those pass and the user/device streaming test confirms no post-cancel network chunks.
