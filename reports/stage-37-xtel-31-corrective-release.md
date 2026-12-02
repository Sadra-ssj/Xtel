# Stage 37 — Corrective release verification (xtel-31)

Date: 2026-12-02

## Workflow result

GitHub Actions run: [46887316827](https://github.com/Sadra-ssj/Xtel/actions/runs/46887316827)

- Source commit: `0aa18c955dd774f7818239c99bbb2fa85bc98e68`
- Branch: `feature/b8-chat-folders-sort`
- Jobs: Release armeabi-v7a — success; Release arm64-v8a — success; Publish to Releases — success.
- Release tag: `xtel-31`
- Verified Git ref `refs/tags/xtel-31` points directly to commit `0aa18c955dd774f7818239c99bbb2fa85bc98e68`, matching the workflow run's `head_sha`.
- Release API confirms both APK assets are attached and release is published (not draft/prerelease).

## APK verification

Both ABI build logs show Gradle `BUILD SUCCESSFUL`, then `zipalign`, `apksigner sign`, and `apksigner verify`. The workflow then checked package/version metadata and rejected any APK containing `testOnly`.

| Property | arm64-v8a | armeabi-v7a |
|---|---:|---:|
| APK size | 44,980,954 bytes | 44,382,946 bytes |
| SHA-256 | `f4a9988da041131c762479f705ff1c5246dd6e58474f1cec1b5b65186fe8f262` | `b349979aa5ba1fb8c0295338b29e7626846a78aac3e3b968e66dd53278cdfc00` |
| Package | `com.xtel.app` | `com.xtel.app` |
| Version | `13.4.0` | `13.4.0` |
| Version code | `73719` | `73719` |

The APK SHA-256 values match the previously verified `xtel-30` APKs byte-for-byte. This corrective run fixes the release tag's source pointer; it does not introduce new application code relative to that earlier build.

## Published downloads

- [Xtel arm64-v8a APK](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-31/Xtel-arm64-v8a.apk)
- [Xtel armeabi-v7a APK](https://github.com/Sadra-ssj/Xtel/releases/download/xtel-31/Xtel-armeabi-v7a.apk)
- [Release page](https://github.com/Sadra-ssj/Xtel/releases/tag/xtel-31)

## Remaining verification

- B12 launcher icon selection and restoring Default: device test pending.
- B13 avatar Share/Copy/Direct Share and interaction preservation: device test pending.
- B6 streaming-download cancellation: source audit is documented in stage-34 and stage-36; no speculative patch applied. Device reproduction and UX decision remain required.
