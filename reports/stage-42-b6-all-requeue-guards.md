# Stage 42 — B6 complete requeue-path guard

Date: 2026-12-02

## Scope

Extended the Stage 41 cancellation patch to cover every stream load request found in FileStreamLoadOperation.

## Changes

- Account-scoped the cancel entry point so a document-ID collision from another Telegram account cannot cancel the wrong active stream.
- Moved initial stream registration and initial loadStreamFile() into the same per-stream lock used by cancellation, after the stream's offset and cancellation state are initialized.
- Guarded the file-missing recovery path: it can no longer cancel-and-recreate a stream operation after the user has canceled.
- Added an immediate post-latch cancellation check so a read awakened by Cancel returns to the buffered-boundary path rather than falling through with a zero-length read.
- Changed close cleanup to remove the stream map entry only if it still points to this exact stream instance.

## Verification

- Exact-match patching is configured against upstream commit 378037ad3c81fe838d8e16fbf3af0b4b58e9f0df.
- Stage 41 patch validation passed: all patches applied, 17 XML resources parsed, and the regenerated patch archive was pushed to the branch.
- Release compilation and device tests remain pending. The Stage 41 release build was superseded before compilation so these final requeue-path guards can be validated together.
