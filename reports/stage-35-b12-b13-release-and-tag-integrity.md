# Stage 35 — B12/B13 release build and source-tag correction

Date: 2026-12-02

## Release build result

Workflow run [46874942046](https://github.com/Sadra-ssj/Xtel/actions/runs/46874942046), built from feature-branch source commit `d6f49deeb907065812133498722475449f60ba49`, completed successfully (both ABI jobs and the publish job).

- Package: `com.xtel.app`
- Version: `13.4.0` (`versionCode=73719`)
- arm64 APK: 44,980,954 bytes; SHA-256 `f4a9988da041131c762479f705ff1c5246dd6e58474f1cec1b5b65186fe8f262`
- armeabi-v7a APK: 44,382,946 bytes; SHA-256 `b349979aa5ba1fb8c0295338b29e7626846a78aac3e3b968e66dd53278cdfc00`
- Both jobs ran `zipalign`, signed with the fixed Xtel keystore, ran `apksigner verify`, checked the package ID, and rejected a `testOnly` manifest. Both jobs completed successfully.
- Certificate SHA-256 fingerprint in both jobs: `C1:FC:7F:26:21:68:0B:25:BB:D4:9D:7C:B8:67:9B:0A:6F:FA:60:CD:E2:8B:FE:42:D2:02:7E:D8:35:C9:7D:89`.
- Release `xtel-30` was published with both APK assets.

## Release tag integrity issue and correction

The first release workflow used `gh release create` without `--target`. GitHub therefore created tag `xtel-30` against the repository default branch rather than explicitly anchoring it to the feature-branch source used by the build. The APK assets themselves were produced by run 46874942046 from the feature branch, but the tag did not identify that source commit.

Corrected `.github/workflows/xtel-release.yml` in commit `0aa18c955dd774f7818239c99bbb2fa85bc98e68` to pass `--target "$GITHUB_SHA"`. This makes each release tag point to the exact commit checked out by its build run.

- Corrective release run: [46887316827](https://github.com/Sadra-ssj/Xtel/actions/runs/46887316827).
- At the time of this report, the corrective run is in progress; its APKs and tag target must be verified before calling the source-tag correction complete.

## B12 / B13 status

- B12 (Gold/Bronze/Purple launcher icons): source patch applies and both ABI APKs compile; actual icon switching still needs device verification.
- B13 (avatar Share/Copy/Direct Share): source patch applies and both ABI APKs compile; avatar tap, story interaction, row tap and share targets still need device verification.
- No device-level behavior is claimed as tested.

## Remaining gate

Verify corrective run 46887316827, confirm tag `xtel-31` points to its exact `head_sha`, and verify the two published APK assets. B6 remains blocked on reproducing the stream-cancel behavior on a device; no speculative playback behavior change was made.
