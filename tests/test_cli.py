import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "cli"))

import android_skills  # noqa: E402


class TestAndroidAgentSkills(unittest.TestCase):
    def test_validate_all_skills_pass(self) -> None:
        errors = android_skills.validate_skills()
        self.assertEqual(errors, [], f"Expected zero validation errors, got: {errors}")

    def test_discover_six_skills(self) -> None:
        skills = android_skills.discover_skills()
        self.assertEqual(len(skills), 6)
        names = {s.name for s in skills}
        self.assertIn("android-compose-starter", names)
        self.assertIn("android-low-ram-optimizer", names)
        self.assertIn("android-github-actions-apk", names)
        self.assertIn("android-notifications-and-services", names)
        self.assertIn("android-security-audit", names)
        self.assertIn("android-compose-testing-ci", names)

    def test_install_all_agents(self) -> None:
        skills = android_skills.discover_skills()
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            for agent in ("codex", "claude", "gemini", "cursor"):
                installed = android_skills.install_for_agent(agent, target, skills)
                self.assertEqual(len(installed), len(skills))
                for p in installed:
                    self.assertTrue(p.is_file(), f"Missing installed file: {p}")

            # Verify Cursor .mdc conversion
            cursor_rule = target / ".cursor" / "rules" / "android-compose-starter.mdc"
            self.assertTrue(cursor_rule.is_file())
            text = cursor_rule.read_text(encoding="utf-8")
            self.assertIn("alwaysApply: false", text)
            self.assertIn("description:", text)

    def test_audit_detects_secrets_and_bloat(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "app" / "src" / "main").mkdir(parents=True)
            (proj / "app" / "src" / "main" / "AndroidManifest.xml").write_text(
                '<manifest><application android:usesCleartextTraffic="true" /></manifest>',
                encoding="utf-8",
            )
            (proj / "app" / "build.gradle.kts").write_text(
                'dependencies { implementation("androidx.compose.material:material-icons-extended") }',
                encoding="utf-8",
            )
            fake_key = "AIza" + "A" * 35
            (proj / "app" / "src" / "main" / "Config.kt").write_text(
                f'const val KEY = "{fake_key}"',
                encoding="utf-8",
            )

            findings = android_skills.audit_android_project(proj)
            rules = {(f.severity, f.rule) for f in findings}
            self.assertIn(("CRITICAL", "hardcoded-secret"), rules)
            self.assertIn(("CRITICAL", "cleartext-traffic"), rules)
            self.assertIn(("WARNING", "icon-bloat"), rules)

    def test_audit_passes_clean_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "app" / "src" / "main").mkdir(parents=True)
            (proj / "gradle" / "wrapper").mkdir(parents=True)
            (proj / ".github" / "workflows").mkdir(parents=True)

            (proj / "app" / "src" / "main" / "AndroidManifest.xml").write_text(
                "<manifest><application /></manifest>",
                encoding="utf-8",
            )
            (proj / "app" / "build.gradle.kts").write_text(
                'plugins { id("org.jetbrains.kotlin.plugin.compose") }\n'
                "android { buildFeatures { compose = true } buildTypes { release { isMinifyEnabled = true } } }",
                encoding="utf-8",
            )
            (proj / "gradle" / "wrapper" / "gradle-wrapper.properties").write_text(
                "distributionUrl=https\\://services.gradle.org/distributions/gradle-8.10.2-bin.zip",
                encoding="utf-8",
            )
            (proj / ".github" / "workflows" / "build.yml").write_text("name: Build", encoding="utf-8")

            findings = android_skills.audit_android_project(proj)
            criticals = [f for f in findings if f.severity == "CRITICAL"]
            warnings = [f for f in findings if f.severity == "WARNING"]
            self.assertEqual(criticals, [])
            self.assertEqual(warnings, [])


if __name__ == "__main__":
    unittest.main()
