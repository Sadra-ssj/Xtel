# Build history

## 2026-12-10 — M0 attempt run 48638695125 (FAILURE)

- Commit: c55896381bce9327807ce8945dbd4fab6453a391
- Run: https://github.com/Sadra-ssj/Xtel/actions/runs/48638695125
- First failed step: Build release APK
- First real error: `Unsupported class file major version 61` during Groovy script compilation (settings/build scripts)
- Root cause: Gradle wrapper 7.0.2 cannot execute on Java 17 (major 61). Upstream ships the same wrapper with AGP 8.4.2; AGP 8.4 requires Gradle ≥ 8.6.
- Fix: distributionUrl → gradle-8.7-bin.zip

## Earlier M0 CI failures (pre-Gradle)

- cmake;3.10.2 missing from SDK package index → install cmake 3.22.1 and patch TMessagesProj/build.gradle at build time
- gradle/actions setup-gradle wrapper checksum rejection → removed setup-gradle; use project ./gradlew only
