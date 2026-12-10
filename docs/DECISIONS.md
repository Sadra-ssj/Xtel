# Decisions

- **D1** Old repository deleted: decayed regex patch anchors, a forward crash that survived every patch, and a signing key exposed in git history.
- **D2** Brand new signing identity; old key permanently retired; no upgrade path from the old APK.
- **D3** All Xtel code lives in `com.xtel.*`; upstream files get minimal annotated hooks only.
- **D4** The architect writes feature code; the agent places, validates, commits, and builds it.
