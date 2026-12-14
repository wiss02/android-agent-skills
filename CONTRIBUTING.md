# Contributing to android-agent-skills

Contributions are welcome! Whether it is a new Android skill, an improvement to the static auditor, or a fix for an agent format, please follow these quick guidelines:

## Adding or Updating a Skill

1. Create a folder under `skills/<skill-name>/SKILL.md`.
2. Include valid YAML frontmatter with `name` (matching the folder name) and a clear `description` (>= 25 characters).
3. Keep each `SKILL.md` concise (<= 250 lines), opinionated, and focused on real build/runtime pitfalls rather than generic prose.
4. Run validation and unit tests locally before opening a PR:

```bash
python3 cli/android_skills.py validate
python3 -m unittest discover -s tests -v
```

## Pull Request Checklist

- [ ] `python3 cli/android_skills.py validate` passes with zero errors.
- [ ] `python3 -m unittest discover -s tests -v` passes completely.
- [ ] Zero third-party Python dependencies added to `cli/android_skills.py`.
- [ ] Updated `README.md` (and `README.es.md` if adding a new skill).
