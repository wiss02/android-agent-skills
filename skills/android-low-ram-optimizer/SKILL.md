---
name: android-low-ram-optimizer
description: Optimize Android apps for low-end 2-4 GB RAM devices by cutting APK size, avoiding heavy SDK bloat, capping in-memory caches, and keeping background CPU usage near zero.
---

# Android Low-RAM & Small-APK Optimizer

Use this skill when building or auditing Android apps targeting budget/entry-level hardware (2–4 GB RAM, Android 8–15, limited storage, and metered mobile data).

## APK Size Budget Rules

1. **Ban Unused Icon Packs:**
   Replace `androidx.compose.material:material-icons-extended` (~15–20 MB) with `material-icons-core` plus individual `VectorDrawable` XML files for the 2–5 custom icons you actually display.
2. **Use Platform Primitives Before Adding SDKs:**
   - Small key-value or <1,000-record catalogs: `SharedPreferences` + `org.json` (built into Android, 0 KB overhead) instead of pulling Room + KSP + Gson/Moshi.
   - Simple JSON REST calls: `HttpURLConnection` on `Dispatchers.IO` instead of Retrofit + OkHttp + Moshi when you only call 1–3 endpoints.
3. **Enable R8 Shrinking & Resource Shrinking on Release:**
   ```kotlin
   buildTypes {
       release {
           isMinifyEnabled = true
           isShrinkResources = true
           proguardFiles(
               getDefaultProguardFile("proguard-android-optimize.txt"),
               "proguard-rules.pro"
           )
       }
   }
   ```
4. **Vector Drawables Over Raster PNGs:**
   Prefer `<vector>` drawables and WebP images. Never bundle uncompressed PNGs in `drawable-xxxhdpi` unless required.

## Runtime RAM & Battery Rules

1. **Cap Every In-Memory Cache and Log List:**
   Every `ConcurrentHashMap`, history list, or LRU cache in a `Service` or singleton repository MUST enforce an upper bound (e.g. `MAX_ITEMS = 100..200`) and evict expired entries.
2. **Zero-Polling Background Services:**
   Never run `while (true) { delay(...) }` loops in a `Service`. Use event-driven Android hooks (`NotificationListenerService`, `WorkManager`, `BroadcastReceiver`) so idle CPU usage stays at `0%`.
3. **Structured Concurrency Cleanup:**
   Always cancel the service `CoroutineScope(SupervisorJob() + Dispatchers.IO)` inside `onDestroy()`.
4. **Prevent Compose Recomposition Storms:**
   - Provide stable `key = { it.id }` on every `LazyColumn` / `LazyRow` `items(...)` block.
   - Avoid allocating `SimpleDateFormat`, `Regex`, or large lists inside `@Composable` bodies without `remember`.

## Audit Checklist

- [ ] Debug APK under `12 MB` (Release APK under `5 MB` for utility apps).
- [ ] Zero unbounded maps/lists in `Application` or `Service` singletons.
- [ ] All `LazyColumn` lists pass explicit `key`.
- [ ] Release build enables `isMinifyEnabled = true` and `isShrinkResources = true`.
