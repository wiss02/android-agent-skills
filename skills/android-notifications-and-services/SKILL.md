---
name: android-notifications-and-services
description: Implement Android NotificationListenerService, RemoteInput direct replies, and Android 13-15 permission flows safely with anti-loop and deduplication safeguards.
---

# Android Notifications, Direct Reply & Services (API 26–35)

Use this skill when building apps that read notifications, send direct replies via `RemoteInput`, or run listener/foreground services reliably across Android 13, 14, and 15.

## Manifest Requirements

Declare `NotificationListenerService` with explicit `android:exported="true"` and the system bind permission:

```xml
<service
    android:name=".service.MyNotificationListener"
    android:exported="true"
    android:label="@string/service_name"
    android:permission="android.permission.BIND_NOTIFICATION_LISTENER_SERVICE">
    <intent-filter>
        <action android:name="android.service.notification.NotificationListenerService" />
    </intent-filter>
</service>
```

## Safe Message Extraction Pattern

1. **Always filter noise first:**
   - Ignore `(notification.flags and Notification.FLAG_GROUP_SUMMARY) != 0`.
   - Ignore `(notification.flags and Notification.FLAG_ONGOING_EVENT) != 0`.
   - Only process notifications from an explicit package allowlist.
2. **Prefer `NotificationCompat.MessagingStyle`:**
   Use `NotificationCompat.MessagingStyle.extractMessagingStyleFromNotification(notification)` to read `conversationTitle` and `messages.lastOrNull()?.text`, falling back to `EXTRA_CONVERSATION_TITLE` / `EXTRA_TITLE` and `EXTRA_BIG_TEXT` / `EXTRA_TEXT`.
3. **Search both standard and WearableExtender actions for `RemoteInput`:**
   Messaging apps sometimes expose direct-reply actions via `Notification.WearableExtender(notification).actions`. Inspect both lists for an action with `allowFreeFormInput == true`.

## Mandatory Anti-Spam & Anti-Loop Safeguards

Every auto-responder MUST implement all 4 protections:
- **Self-echo suppression:** Store the exact text last sent for each `chatKey` and silently skip any notification echoing that text.
- **Duplicate re-post suppression:** Track `(chatKey, lastMessage)` because Android re-posts notifications when badges or unread counts update.
- **In-flight lock (`ConcurrentHashMap.putIfAbsent`):** Prevent duplicate concurrent replies when two notifications arrive within milliseconds.
- **Per-chat cooldown + human-like delay:** Enforce a configurable cooldown window and re-check the master ON/OFF toggle after any delay before calling `PendingIntent.send(...)`.

## Android 13–15 Sideloaded APK Gotcha ("Restricted Settings")

On Android 13+, APKs installed outside Google Play have **Notification Access** grayed out by default. Always document and surface this step to users:
> **Settings → Apps → [App Name] → `⋮` (top-right menu) → Allow restricted settings** → then enable Notification Access.
