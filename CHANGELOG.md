# Changelog

## [1.0.0] - 2026-12-14

### Added
- 6 production-tested Android AI agent skills:
  - `android-compose-starter`
  - `android-low-ram-optimizer`
  - `android-github-actions-apk`
  - `android-notifications-and-services`
  - `android-security-audit`
  - `android-compose-testing-ci`
- Zero-dependency Python 3 CLI (`cli/android_skills.py`) with `list`, `install`, `validate`, and `audit` subcommands.
- One-command installer (`install.sh`) supporting Codex, Claude Code, Cursor (`.mdc`), and Gemini CLI.
- Automated `unittest` suite and GitHub Actions CI matrix (Python 3.10–3.12).
