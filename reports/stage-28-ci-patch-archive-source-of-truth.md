# Stage 28 — CI always rebuilds the patch archive

Date: 2026-12-02

## Change

The release workflow now runs `patch_files/make_zip.py` and then `make_zip.py --check` before unzipping `Xtel-patch.zip`.

This makes the tracked `patch_files/` tree the authoritative source at build time. A patcher update can no longer be silently omitted from the release because a stale ZIP was committed or forgotten.

## Verification

- Workflow YAML block updated on `feature/b8-chat-folders-sort`.
- The new step is before the existing archive validation and before the long Gradle build.
- The in-flight run `46866735796` was already started from an earlier commit and does not include this change. A subsequent run is required to exercise the new step.

## Scope

No Android application source or runtime behavior changed in this stage.
