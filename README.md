<p align="center">
  <img src="assets/banner.svg" alt="android-agent-skills banner" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/wiss02/android-agent-skills/actions/workflows/ci.yml">
    <img src="https://github.com/wiss02/android-agent-skills/actions/workflows/ci.yml/badge.svg" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/skills-6%20production%20guides-3DDC84?style=flat" alt="6 Skills" />
  <img src="https://img.shields.io/badge/dependencies-zero%20(stdlib%20only)-60A5FA?style=flat" alt="Zero Dependencies" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License" />
  </a>
</p>

<p align="center">
  <b>English</b> | <a href="README.es.md">Español</a>
</p>

---

**Stop AI coding agents from generating broken Gradle configs, 25 MB bloated APKs, and Android 13–15 permission bugs.**

`android-agent-skills` is a curated, battle-tested collection of **Agent Skills** + a **zero-dependency Python CLI** that installs directly into **Codex**, **Claude Code**, **Cursor**, and **Gemini CLI**, and audits any Android repository locally in seconds.

## Why This Exists

Out of the box, coding agents routinely stumble on Android specifics:
- Mixing Kotlin 2.0+ with legacy `composeOptions` instead of `org.jetbrains.kotlin.plugin.compose`
- Pulling `material-icons-extended` (+15–20 MB) into tiny utility apps
- Breaking Android 13–15 `NotificationListenerService` & `RemoteInput` flows
- Writing GitHub Actions workflows that fail when `gradle-wrapper.jar` isn't committed
- Shipping `usesCleartextTraffic="true"` or hardcoded API keys

Drop these skills into your project so your agent builds **first-try green APKs calibrated even for 2–4 GB RAM phones**.

---

## Quick Start (1 Command)

Clone once and install into any Android project:

```bash
git clone https://github.com/wiss02/android-agent-skills.git
cd android-agent-skills

# Install for all supported agents (Codex, Claude Code, Cursor, Gemini CLI)
./install.sh all /path/to/your-android-project
```

Or target a single agent:

```bash
python3 cli/android_skills.py install --agent codex  --target /path/to/project
python3 cli/android_skills.py install --agent claude --target /path/to/project
python3 cli/android_skills.py install --agent cursor --target /path/to/project
python3 cli/android_skills.py install --agent gemini --target /path/to/project
```

| Agent | Installed Path | Format |
| :--- | :--- | :--- |
| **Codex** | `.agents/skills/<skill>/SKILL.md` | Agent Skill Markdown |
| **Claude Code** | `.claude/skills/<skill>/SKILL.md` | Agent Skill Markdown |
| **Gemini CLI** | `.gemini/skills/<skill>/SKILL.md` | Agent Skill Markdown |
| **Cursor** | `.cursor/rules/<skill>.mdc` | Cursor Rule (`.mdc`) |

---

## Included Skills

| Skill | What It Prevents / Solves |
| :--- | :--- |
| [`android-compose-starter`](skills/android-compose-starter/SKILL.md) | Clean Kotlin 2.0 + AGP 8.7 + Compose BOM + Material 3 setup that compiles on the first try. |
| [`android-low-ram-optimizer`](skills/android-low-ram-optimizer/SKILL.md) | Keeps APKs lean (<10 MB debug / <5 MB release), caps RAM caches, and avoids idle battery drain on 2–4 GB phones. |
| [`android-github-actions-apk`](skills/android-github-actions-apk/SKILL.md) | Zero-PC cloud APK compilation with `gradle/actions/setup-gradle`, artifact uploads, and tagged GitHub Releases. |
| [`android-notifications-and-services`](skills/android-notifications-and-services/SKILL.md) | Reliable `NotificationListenerService` + `RemoteInput` direct reply with anti-loop/echo guards and Android 13–15 Restricted Settings guidance. |
| [`android-security-audit`](skills/android-security-audit/SKILL.md) | Pre-release checklist for secrets, cleartext HTTP, exported components, WebView risks, and safe backups. |
| [`android-compose-testing-ci`](skills/android-compose-testing-ci/SKILL.md) | Fast JVM unit tests & Android Lint in CI without slow, flaky emulators. |

---

## Built-In Android Static Auditor (No API Key Needed)

Audit any Android project locally in < 1 second:

```bash
python3 cli/android_skills.py audit /path/to/your-android-project
```

Example output:

```text
Android Project Audit: /path/to/MarketBotAndroid

  [PASS    ] hardcoded-secret: No hardcoded API keys or tokens detected
  [PASS    ] icon-bloat: No heavy material-icons-extended bloat detected
  [PASS    ] kotlin2-compose-plugin: Kotlin 2.0 Compose compiler plugin configured
  [PASS    ] gradle-wrapper: gradle-wrapper.properties present
  [PASS    ] github-actions-ci: GitHub Actions workflow configured

Summary: 5 passed, 0 warning(s), 0 critical
```

Supports `--json` for CI pipelines (`python3 cli/android_skills.py audit . --json`).

---

## Validate & Test Locally

Zero external packages required — pure Python 3.10+ standard library:

```bash
python3 cli/android_skills.py list
python3 cli/android_skills.py validate
python3 -m unittest discover -s tests -v
```

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a new Android skill or auditor rule.

## License

Released under the [MIT License](LICENSE).
