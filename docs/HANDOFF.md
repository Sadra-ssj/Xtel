# Handoff

- Milestone: M0
- HEAD should be the Gradle-wrapper fix commit after this push
- Upstream pin unchanged: release-11.4.2-5469 / fb2e545101f41303f1e2712de2e7611a9335f1c3
- Package: com.xtel.app
- CI: .github/workflows/xtel-release.yml matrix arm64-v8a + armeabi-v7a
- Required secrets (names only): TG_API_ID, TG_API_HASH, XTEL_KEYSTORE_B64, XTEL_KEYSTORE_PASS, XTEL_KEY_ALIAS
- Do not start M1 until both ABIs publish under release xtel-m0
