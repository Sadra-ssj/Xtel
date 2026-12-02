# Stage 44 — B6 duplicate-anchor count correction

Date: 2026-12-02

## Cause

Stage 43's fresh-clone validation stopped at an exact-match guard because the same post-latch condition occurs twice in the upstream read loop: once after the scheduling lock and once after the latch wait. The intended change must apply to both occurrences.

## Correction

- Set the exact replacement count to 2 for the two identical post-latch checks.
- Both checks now treat either an explicit download cancellation or a closed stream as a reason to continue to the loop boundary, preventing file access after close and preventing requeue.
- All Stage 43 changes remain in place: early close state transition under cancelLock, account-scoped cancellation, guarded recovery requeue, and conditional stream-map removal.

## Verification

Stage 43 failed during patch application before source compilation. Stage 44 triggers a fresh exact-match patch validation and both ABI release builds. B6 remains open pending device playback/cancel verification.
