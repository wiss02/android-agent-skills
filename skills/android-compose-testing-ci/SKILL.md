---
name: android-compose-testing-ci
description: Design fast, deterministic Android JVM unit tests and static checks that run in under 60 seconds in CI without requiring slow Android emulators.
---

# Fast Android Testing & CI Without Emulators

Use this skill to keep Android repositories reliably green in CI while avoiding flaky, slow emulator jobs whenever pure JVM tests can cover the business logic.

## Architecture Rule: Separate Pure Logic From Android Framework

Keep business rules, parsers, text matchers, state reducers, and API payload builders in **pure Kotlin** packages (no `android.content.*` or `android.os.*` imports). That lets `gradle testDebugUnitTest` run hundreds of tests in ~3 seconds on any Linux CI runner.

## Recommended Test Dependencies (`app/build.gradle.kts`)

```kotlin
dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test:1.9.0")
}
```

## What to Test First (High ROI)

1. **Parsers & Matchers:** Normalization (accents, uppercase, punctuation), edge cases (empty strings, emojis, partial tokens), and scoring tie-breakers.
2. **State & Rules Engines:** Mode switches (e.g. local fallback when an API key is missing or remote call fails), cooldown/rate-limit math, and sold-out / disabled flags.
3. **Serialization Round-Trips:** JSON/model encode → decode invariants with missing optional fields (schema backwards compatibility).
4. **Static Verification in CI:**
   - `gradle testDebugUnitTest --no-daemon`
   - `gradle lintDebug --no-daemon` (catches missing permissions, invalid resource references, and API-level mismatches).

## Avoiding Common Test Pitfalls

- **Android `org.json` stub error on JVM:** In local unit tests, `org.json.JSONObject` is stubbed unless you add `testOptions { unitTests.isReturnDefaultValues = true }` or `testImplementation("org.json:json:20240303")` so real JSON parsing runs on the JVM.
- **Flaky wall-clock tests:** Inject a `clock: () -> Long = { System.currentTimeMillis() }` lambda into cooldown/throttle classes so tests control time deterministically without `Thread.sleep`.
