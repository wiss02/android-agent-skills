---
name: android-compose-starter
description: Scaffold modern, zero-bloat Android apps with Kotlin 2.0, AGP 8.7+, Jetpack Compose BOM, Material 3, and pure Compose themes without XML or annotation-processor failures.
---

# Android Compose Starter (Kotlin 2.0 + Material 3)

Use this skill when creating a new Android application or upgrading an existing Gradle configuration so it compiles cleanly on the first build locally and in CI.

## Non-Negotiable Stack Baseline

- **Gradle:** `8.10.2` (set in `gradle/wrapper/gradle-wrapper.properties`)
- **AGP:** `8.7.2`
- **Kotlin:** `2.0.21` **plus** `org.jetbrains.kotlin.plugin.compose` version `2.0.21`
- **Java toolchain:** `JavaVersion.VERSION_17` (`jvmTarget = "17"`)
- **SDK:** `compileSdk = 35`, `targetSdk = 35`, `minSdk = 26`
- **Compose BOM:** `androidx.compose:compose-bom:2024.12.01`

## Critical Pitfalls Agents Must Avoid

1. **Missing Compose Compiler Plugin on Kotlin 2.0+:**
   Never use `composeOptions { kotlinCompilerExtensionVersion = ... }` with Kotlin 2.0+. Always apply `id("org.jetbrains.kotlin.plugin.compose")` in both root and `:app` `build.gradle.kts`.
2. **Broken XML Theme Parents:**
   Do not reference `Theme.Material3.DayNight.NoActionBar` in `themes.xml` unless `com.google.android.material:material` is explicitly declared. For pure Compose apps, use:
   ```xml
   <style name="Theme.App" parent="android:Theme.Material.Light.NoActionBar" />
   ```
3. **Deprecated `LocalLifecycleOwner` Import:**
   Add `implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")` and import `androidx.lifecycle.compose.LocalLifecycleOwner` instead of `androidx.compose.ui.platform.LocalLifecycleOwner`.
4. **Heavy Icon Bloat:**
   Avoid `androidx.compose.material:material-icons-extended` unless strictly needed (it adds ~15–20 MB to debug APKs). Use `androidx.compose.material:material-icons-core` or targeted vector drawables.
5. **Missing Adaptive Icons:**
   For `minSdk >= 26`, provide `res/mipmap-anydpi-v26/ic_launcher.xml` and `ic_launcher_round.xml` backed by vector drawables (`ic_launcher_background.xml` and `ic_launcher_foreground.xml`) so builds never fail on missing PNG mipmaps.

## Recommended Clean Structure

```text
app/src/main/java/<package>/
├── MainActivity.kt
├── data/          # Immutable data classes + StateFlow repositories
├── domain/        # Pure Kotlin logic (easy to unit test on JVM)
├── service/       # Android services / helpers
└── ui/
    ├── theme/     # Material 3 dynamic & fallback color schemes
    └── screens/   # Stateless/state-hoisted Compose screens
```

## Verification Checklist Before Finishing

- [ ] Root `build.gradle.kts` declares `com.android.application`, `org.jetbrains.kotlin.android`, and `org.jetbrains.kotlin.plugin.compose`.
- [ ] `settings.gradle.kts` uses `RepositoriesMode.FAIL_ON_PROJECT_REPOS` with `google()` and `mavenCentral()`.
- [ ] Every icon referenced in `Icons.Default.*` exists in `material-icons-core` (or `material-icons-extended` is intentionally justified).
- [ ] All user-visible strings, package IDs, and `AndroidManifest.xml` entries match the configured `namespace` and `applicationId`.
