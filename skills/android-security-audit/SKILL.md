---
name: android-security-audit
description: Perform a practical pre-release security and privacy audit on Android repositories covering secrets, exported components, cleartext HTTP, WebView risks, and storage safety.
---

# Android Pre-Release Security Audit

Use this skill before publishing an Android repository, opening a PR, or releasing an APK to verify there are no exposed secrets or high-severity Android misconfigurations.

## High-Priority Checks

1. **Hardcoded Secrets & API Keys:**
   Scan source files, `strings.xml`, `build.gradle.kts`, and `google-services.json` for patterns like `AIza[0-9A-Za-z_-]{35}`, `sk-[A-Za-z0-9]{20,}`, `gsk_[A-Za-z0-9]{20,}`, `ghp_`, `gho_`, or hardcoded passwords. User-supplied API keys must be entered at runtime and never committed to git.
2. **Cleartext HTTP Traffic:**
   Ensure `android:usesCleartextTraffic="true"` is NOT enabled in `AndroidManifest.xml` (except in `debug` manifests if strictly needed for `localhost`). All external API endpoints must use `https://`.
3. **Exported Components (`AndroidManifest.xml`):**
   Audit every `<activity>`, `<service>`, `<receiver>`, and `<provider>` with `android:exported="true"`.
   - Launcher activities and system-bound services (protected by `android:permission="android.permission.BIND_..."`) are expected.
   - Any other exported component without a permission guard is an attack surface — set `android:exported="false"` unless external apps must invoke it.
4. **Backup & Debug Flags:**
   - Never hardcode `android:debuggable="true"` in `AndroidManifest.xml`.
   - For apps storing sensitive tokens, configure `android:allowBackup="false"` or explicit `android:dataExtractionRules` / `android:fullBackupContent` excluding secret preference files.
5. **WebView & PendingIntent Hygiene:**
   - Avoid `setJavaScriptEnabled(true)` on untrusted URLs; never expose `@JavascriptInterface` to arbitrary web pages.
   - Always pass `PendingIntent.FLAG_IMMUTABLE` (or `FLAG_MUTABLE` only when strictly required for `RemoteInput` / inline replies) with explicit `Intent` components.
6. **Network & Input Safety:**
   - Always URL-encode dynamic query parameters (`URLEncoder.encode(..., "UTF-8")`).
   - Set explicit connect and read timeouts (`10–15s`) on all `HttpURLConnection` / HTTP clients and disconnect in `finally`.

## Output Format for Audit Reports

Group findings by severity:
- **CRITICAL:** Exposed credentials, unguarded exported receivers/providers, cleartext sensitive traffic.
- **WARNING:** Missing release minification, overly broad permissions, missing network timeouts, unbounded caches.
- **PASS:** Confirmed clean controls.
