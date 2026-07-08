# Demo Artifacts

This folder contains demo-only source material for local preview generation.

Do not use these files as resume content for a real user. For all resume generation, use the user's provided source resume or JSON, then validate against `references/template-schema.md`.

Current demo files:

- `demo_resume.json`: sample JSON used only to regenerate `skills/landing/demo_preview_*.html` and `skills/landing/demo_comparison.html`.
- `demo_raw.txt`: synthetic source text that shows how raw resume material can be turned into JSON.

The demo person, school, company, phone number, email, projects, certificates, and results are fictional. Do not replace a real user's missing information with this sample content.

To refresh the landing-page demo previews:

```bash
python scripts/generate_resume.py validate examples/demo_resume.json
python scripts/build_preview.py examples/demo_resume.json skills/landing/resume.html skills/landing --base-name demo
```
