#!/usr/bin/env python3
"""
android-agent-skills CLI
Zero-dependency tool to list, install, validate, and audit Android projects
for Codex, Claude Code, Cursor, and Gemini CLI.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"

AGENT_TARGETS = {
    "codex": ".agents/skills",
    "claude": ".claude/skills",
    "gemini": ".gemini/skills",
    "cursor": ".cursor/rules",
}

SECRET_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("Google/Gemini API Key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("OpenAI-style Secret Key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Groq API Key", re.compile(r"\bgsk_[A-Za-z0-9]{20,}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}\b")),
]

SKIP_DIRS = {".git", ".gradle", "build", ".idea", "node_modules", "__pycache__"}


@dataclass
class SkillMeta:
    name: str
    description: str
    path: Path
    line_count: int


@dataclass
class AuditFinding:
    severity: str  # CRITICAL, WARNING, PASS
    rule: str
    message: str
    file: Optional[str] = None


def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter '---'")

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break

    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter '---'")

    meta: Dict[str, str] = {}
    for raw in lines[1:end_idx]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            raise ValueError(f"Invalid frontmatter line: {raw!r}")
        key, value = stripped.split(":", 1)
        meta[key.strip()] = value.strip().strip('"').strip("'")

    body = "\n".join(lines[end_idx + 1 :]).strip()
    return meta, body


def discover_skills(skills_dir: Path = SKILLS_DIR) -> List[SkillMeta]:
    skills: List[SkillMeta] = []
    if not skills_dir.exists():
        return skills

    for child in sorted(skills_dir.iterdir()):
        skill_file = child / "SKILL.md"
        if child.is_dir() and skill_file.is_file():
            content = skill_file.read_text(encoding="utf-8")
            meta, _ = parse_frontmatter(content)
            skills.append(
                SkillMeta(
                    name=meta.get("name", child.name),
                    description=meta.get("description", ""),
                    path=skill_file,
                    line_count=len(content.splitlines()),
                )
            )
    return skills


def cmd_list(args: argparse.Namespace) -> int:
    skills = discover_skills()
    if args.json:
        payload = [
            {
                "name": s.name,
                "description": s.description,
                "path": str(s.path.relative_to(REPO_ROOT)),
                "lines": s.line_count,
            }
            for s in skills
        ]
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print(f"Found {len(skills)} Android agent skills:\n")
    for s in skills:
        print(f"  - {s.name} ({s.line_count} lines)")
        print(f"    {s.description}\n")
    return 0


def install_for_agent(
    agent: str,
    target_root: Path,
    selected: List[SkillMeta],
) -> List[Path]:
    installed: List[Path] = []
    dest_base = target_root / AGENT_TARGETS[agent]
    dest_base.mkdir(parents=True, exist_ok=True)

    for skill in selected:
        if agent == "cursor":
            content = skill.path.read_text(encoding="utf-8")
            meta, body = parse_frontmatter(content)
            mdc = (
                "---\n"
                f"description: {meta.get('description', '')}\n"
                "globs:\n"
                "alwaysApply: false\n"
                "---\n\n"
                f"{body}\n"
            )
            out_file = dest_base / f"{skill.name}.mdc"
            out_file.write_text(mdc, encoding="utf-8")
            installed.append(out_file)
        else:
            skill_dest_dir = dest_base / skill.name
            skill_dest_dir.mkdir(parents=True, exist_ok=True)
            out_file = skill_dest_dir / "SKILL.md"
            shutil.copy2(skill.path, out_file)
            installed.append(out_file)

    return installed


def cmd_install(args: argparse.Namespace) -> int:
    all_skills = discover_skills()
    if args.skill:
        wanted = set(args.skill)
        selected = [s for s in all_skills if s.name in wanted]
        missing = wanted - {s.name for s in selected}
        if missing:
            print(f"Error: unknown skill(s): {', '.join(sorted(missing))}", file=sys.stderr)
            return 1
    else:
        selected = all_skills

    target_root = Path(args.target).expanduser().resolve()
    agents = list(AGENT_TARGETS.keys()) if args.agent == "all" else [args.agent]

    total = 0
    for agent in agents:
        paths = install_for_agent(agent, target_root, selected)
        total += len(paths)
        print(f"[{agent}] Installed {len(paths)} skill(s) into {target_root / AGENT_TARGETS[agent]}")

    print(f"\nDone! {total} file(s) installed.")
    return 0


def validate_skills(skills_dir: Path = SKILLS_DIR) -> List[str]:
    errors: List[str] = []
    if not skills_dir.exists():
        return [f"Skills directory not found: {skills_dir}"]

    skill_dirs = [d for d in sorted(skills_dir.iterdir()) if d.is_dir()]
    if not skill_dirs:
        return ["No skill folders found inside skills/"]

    seen_names = set()
    for folder in skill_dirs:
        skill_file = folder / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{folder.name}: missing SKILL.md")
            continue

        content = skill_file.read_text(encoding="utf-8")
        lines = content.splitlines()
        if len(lines) > 250:
            errors.append(f"{folder.name}: SKILL.md is too long ({len(lines)} lines > 250)")

        try:
            meta, body = parse_frontmatter(content)
        except ValueError as exc:
            errors.append(f"{folder.name}: {exc}")
            continue

        name = meta.get("name", "")
        desc = meta.get("description", "")

        if not name:
            errors.append(f"{folder.name}: missing 'name' in frontmatter")
        elif name != folder.name:
            errors.append(f"{folder.name}: frontmatter name '{name}' does not match folder name")
        elif name in seen_names:
            errors.append(f"{folder.name}: duplicate skill name '{name}'")
        else:
            seen_names.add(name)

        if len(desc) < 25:
            errors.append(f"{folder.name}: description is too short (<25 chars)")

        if len(body) < 150:
            errors.append(f"{folder.name}: markdown body is too short (<150 chars)")

    return errors


def cmd_validate(_: argparse.Namespace) -> int:
    errors = validate_skills()
    if errors:
        print("Skill validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    skills = discover_skills()
    print(f"Validation PASSED: {len(skills)} skills verified with valid frontmatter and structure.")
    return 0


def audit_android_project(project_dir: Path) -> List[AuditFinding]:
    findings: List[AuditFinding] = []
    root = project_dir.resolve()

    if not root.is_dir():
        return [AuditFinding("CRITICAL", "project-exists", f"Directory not found: {root}")]

    # 1. Secret scan
    secret_hits = 0
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".apk", ".jar", ".zip", ".keystore", ".jks"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        rel = str(path.relative_to(root))
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                secret_hits += 1
                findings.append(
                    AuditFinding("CRITICAL", "hardcoded-secret", f"Possible {label} found", rel)
                )

    if secret_hits == 0:
        findings.append(AuditFinding("PASS", "hardcoded-secret", "No hardcoded API keys or tokens detected"))

    # 2. Manifest checks
    manifests = [p for p in root.rglob("AndroidManifest.xml") if not any(part in SKIP_DIRS for part in p.parts)]
    if not manifests:
        findings.append(AuditFinding("WARNING", "manifest-missing", "No AndroidManifest.xml found"))
    for manifest in manifests:
        rel = str(manifest.relative_to(root))
        content = manifest.read_text(encoding="utf-8", errors="ignore")
        if 'usesCleartextTraffic="true"' in content:
            findings.append(
                AuditFinding("CRITICAL", "cleartext-traffic", "android:usesCleartextTraffic=\"true\" is enabled", rel)
            )
        if 'debuggable="true"' in content:
            findings.append(
                AuditFinding("CRITICAL", "debuggable-manifest", "android:debuggable=\"true\" hardcoded in manifest", rel)
            )

    # 3. Gradle & Low-RAM checks
    gradle_files = [
        p
        for p in root.rglob("build.gradle*")
        if not any(part in SKIP_DIRS for part in p.parts)
    ]
    found_bloat = False
    found_compose = False
    found_compose_plugin = False
    found_minify_false = False

    for gf in gradle_files:
        rel = str(gf.relative_to(root))
        content = gf.read_text(encoding="utf-8", errors="ignore")
        if "material-icons-extended" in content:
            found_bloat = True
            findings.append(
                AuditFinding(
                    "WARNING",
                    "icon-bloat",
                    "material-icons-extended adds ~15-20 MB; prefer material-icons-core for low-RAM devices",
                    rel,
                )
            )
        if "compose = true" in content or "compose true" in content:
            found_compose = True
        if "org.jetbrains.kotlin.plugin.compose" in content:
            found_compose_plugin = True
        if re.search(r"release\s*\{[^}]*isMinifyEnabled\s*=\s*false", content, re.DOTALL):
            found_minify_false = True
            findings.append(
                AuditFinding(
                    "WARNING",
                    "release-minify-disabled",
                    "Release build has isMinifyEnabled = false (consider enabling R8 shrinking)",
                    rel,
                )
            )

    if not found_bloat and gradle_files:
        findings.append(AuditFinding("PASS", "icon-bloat", "No heavy material-icons-extended bloat detected"))
    if found_compose and found_compose_plugin:
        findings.append(AuditFinding("PASS", "kotlin2-compose-plugin", "Kotlin 2.0 Compose compiler plugin configured"))
    elif found_compose and not found_compose_plugin:
        findings.append(
            AuditFinding(
                "WARNING",
                "kotlin2-compose-plugin",
                "Compose enabled without org.jetbrains.kotlin.plugin.compose (required for Kotlin 2.0+)",
            )
        )
    if gradle_files and not found_minify_false:
        findings.append(AuditFinding("PASS", "release-minify", "Release minification check passed"))

    # 4. Cloud CI & Wrapper checks
    wrapper_props = root / "gradle" / "wrapper" / "gradle-wrapper.properties"
    if wrapper_props.is_file():
        findings.append(AuditFinding("PASS", "gradle-wrapper", "gradle-wrapper.properties present"))
    else:
        findings.append(AuditFinding("WARNING", "gradle-wrapper", "Missing gradle/wrapper/gradle-wrapper.properties"))

    workflows_dir = root / ".github" / "workflows"
    if workflows_dir.is_dir() and any(workflows_dir.glob("*.y*ml")):
        findings.append(AuditFinding("PASS", "github-actions-ci", "GitHub Actions workflow configured"))
    else:
        findings.append(
            AuditFinding("WARNING", "github-actions-ci", "No GitHub Actions workflow found for automated APK builds")
        )

    return findings


def cmd_audit(args: argparse.Namespace) -> int:
    findings = audit_android_project(Path(args.project_dir))
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2, ensure_ascii=False))
    else:
        print(f"Android Project Audit: {Path(args.project_dir).resolve()}\n")
        for f in findings:
            loc = f" ({f.file})" if f.file else ""
            print(f"  [{f.severity:<8}] {f.rule}: {f.message}{loc}")

        crit = sum(1 for f in findings if f.severity == "CRITICAL")
        warn = sum(1 for f in findings if f.severity == "WARNING")
        ok = sum(1 for f in findings if f.severity == "PASS")
        print(f"\nSummary: {ok} passed, {warn} warning(s), {crit} critical")

    has_critical = any(f.severity == "CRITICAL" for f in findings)
    return 1 if has_critical else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="android-skills",
        description="Install, validate, and audit Android AI agent skills for Codex, Claude Code, Cursor, and Gemini CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List all available Android agent skills")
    p_list.add_argument("--json", action="store_true", help="Output as JSON")
    p_list.set_defaults(func=cmd_list)

    p_install = sub.add_parser("install", help="Install skills into your project for an AI coding agent")
    p_install.add_argument(
        "--agent",
        choices=["codex", "claude", "cursor", "gemini", "all"],
        default="all",
        help="Target agent format (default: all)",
    )
    p_install.add_argument("--target", default=".", help="Target project directory (default: current directory)")
    p_install.add_argument("--skill", action="append", help="Install only specific skill(s) (repeatable)")
    p_install.set_defaults(func=cmd_install)

    p_validate = sub.add_parser("validate", help="Validate all skill files and YAML frontmatter")
    p_validate.set_defaults(func=cmd_validate)

    p_audit = sub.add_parser("audit", help="Run static low-RAM, CI, and security checks on an Android project")
    p_audit.add_argument("project_dir", help="Path to the Android project directory")
    p_audit.add_argument("--json", action="store_true", help="Output audit report as JSON")
    p_audit.set_defaults(func=cmd_audit)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
