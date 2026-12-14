---
name: android-github-actions-apk
description: Configure reliable GitHub Actions workflows to compile Android APKs and AABs in the cloud without a local PC, including Gradle caching, artifact uploads, and tagged GitHub Releases.
---

# Android Cloud APK Builds via GitHub Actions

Use this skill to give any Android repository zero-PC cloud compilation with automatic downloadable APKs on every push, manual trigger, or version tag.

## Why Use `gradle/actions/setup-gradle`

Many mobile-created or AI-generated repos omit the binary `gradle/wrapper/gradle-wrapper.jar`. Using `gradle/actions/setup-gradle@v4` with an explicit `gradle-version` guarantees reproducible cloud builds without committing binary jars, while keeping `gradle/wrapper/gradle-wrapper.properties` valid for Android Studio.

## Production Workflow Template (`.github/workflows/build-apk.yml`)

```yaml
name: Build Android APK

on:
  push:
    branches: [ main, master ]
    tags: [ 'v*' ]
  workflow_dispatch:

permissions:
  contents: write

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'

      - name: Set up Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.10.2'

      - name: Run JVM unit tests
        run: gradle testDebugUnitTest --no-daemon

      - name: Build Debug APK
        run: gradle assembleDebug --no-daemon

      - name: Upload APK artifact
        uses: actions/upload-artifact@v4
        with:
          name: app-debug-apk
          path: app/build/outputs/apk/debug/app-debug.apk
          retention-days: 30

      - name: Attach APK to GitHub Release on tags
        if: startsWith(github.ref, 'refs/tags/v')
        uses: softprops/action-gh-release@v2
        with:
          files: app/build/outputs/apk/debug/app-debug.apk
```

## Signing Release APKs Safely (Optional)

- Never commit `.jks` keystores or passwords to git.
- Store `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, and `KEY_PASSWORD` in **GitHub Repository Secrets**.
- Decode `KEYSTORE_BASE64` to a temporary path inside the job step and delete it in an `if: always()` cleanup step.

## Troubleshooting Common CI Failures

- **`SDK location not found`**: `ubuntu-latest` sets `ANDROID_HOME` automatically; ensure no broken hardcoded `sdk.dir` in `local.properties` was committed (keep `local.properties` in `.gitignore`).
- **Out of memory during dexing**: Set `org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8` in `gradle.properties`.
- **Push rejected on `.github/workflows/*.yml`**: The git/CLI OAuth token requires the `workflow` scope (`gh auth login --scopes repo,workflow`).
