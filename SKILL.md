---
name: resume-optimizer-combined-release
description: Generate, optimize, validate, edit, and preview Chinese resumes from JSON or source resume material. Use when the user asks to improve a resume, generate editable HTML/DOCX resume previews, match the target Chinese resume structure, create four preview themes, create same-page preview/comparison pages, or update this local resume optimizer skill.
---

# Resume Optimizer Combined Release

Use this skill to generate Chinese resume content and preview pages that follow the target Chinese resume template.

## Required Template Rules

Before generating or changing resume output, read `references/template-schema.md`. It defines the required content structure, section order, JSON fields, and rendering rules.

The default section order is:

1. 姓名
2. 出生年月 / 联系电话
3. 籍贯 / 邮箱
4. 教育背景
5. 实习经历
6. 项目经历
7. 技能特长
8. 证书荣誉
9. 自我评价

Do not rename `技能特长` to `专业技能`. Do not rename `证书荣誉` to `资格证书`.

Project experience with `narrative` must render as:

- `项目简介：...`
- `项目过程：`
- `①步骤：...`
- `②步骤：...`
- `③步骤：...`
- `项目成果：...`

Keep the original step name in the step body when present, for example `①步骤：资产梳理：...`.

## Main Scripts

Use `scripts/generate_resume.py` for deterministic resume generation.

Common commands:

```bash
python scripts/generate_resume.py build <resume.json> <output_dir> --theme simple
python scripts/generate_resume.py build-all <resume.json> <output_dir>
```

Use `scripts/build_preview.py` to generate the four static landing-page preview files from `skills/landing/resume.html` and one comparison page from `skills/landing/comparison.html`:

```bash
python scripts/build_preview.py examples/demo_resume.json skills/landing/resume.html skills/landing --base-name demo
```

Use `scripts/verify_skill.py` after generation to verify the whole workflow contract:

```bash
python scripts/verify_skill.py --resume-json examples/demo_resume.json --base-name demo
```

## Full Resume Optimization Workflow

This skill has two layers: content optimization and preview generation. Do not skip the content optimization layer when the user asks to improve, rewrite, audit, or tailor a resume.

1. **Read the rules first**
   - Read `SKILL.md`.
   - Read `references/template-schema.md`.
   - Treat `references/template-schema.md` as the only content template authority.

2. **Extract user-provided facts**
   - Use only the user's resume/source files and user-provided JD.
   - Do not copy facts from `examples/*` or generated preview pages.
   - Preserve evidence for schools, companies, dates, projects, certificates, tools, and measurable results.

3. **Analyze the JD when provided**
   - Use `references/jd-analysis-rules.md`.
   - Extract 3 core capabilities, 2 hidden preferences, 10 keywords, and optimization directions.
   - If no JD is provided, infer only a conservative target direction from the user's stated role.

4. **Run resume audit**
   - Use `references/audit-checklist.md`.
   - Check career story, keyword alignment, consistency, weak bullets, unsupported skills, and low-value content.

5. **Run red-flag detection**
   - Use `references/red-flags.md`.
   - Check outsourcing/OD wording, time conflicts, unsupported claims, toy projects, frequent job changes, gaps, terminology errors, and overuse of `精通`.
   - Fix wording conservatively; do not hide or fabricate facts.

6. **Extract value**
   - Use `references/value-extraction.md`.
   - Identify deliverables, users/process impact, measurable results, missing metrics, and follow-up questions.
   - If information is missing, still generate a conservative first version from known facts. Put questions and missing evidence into `missing_info`, not into the resume body.

7. **Rewrite content**
   - Use `references/star-rewrite-guide.md`.
   - Convert weak descriptions into action/result bullets.
   - Missing metrics must be marked conservatively or written as observable outcomes; do not invent numbers.
   - Project experience quality is the STAR/asset-delivery gate: each process step should include action, method/tool, and deliverable. Missing project outcomes should become `missing_info` or `optimization_notes`.
   - Skills, tools, certificates, and results must have evidence in the source resume, education, internship, project, or certificate sections. If evidence is weak, downgrade wording and add an `evidence_notes` item.

8. **Assemble target-template JSON**
   - Use the required fields and section names from `references/template-schema.md`.
   - Preserve the user's original experience module type when it is clear: if the source says `实习经历`, keep `实习经历`; if it says `工作经历`, keep `工作经历`.
   - Treat `校外经历`, `校外工作经历`, `在校工作经历`, internships, part-time roles, and formal employment as experience sections, not as `项目经历`, unless the source explicitly labels them as a project or provides project-style scope/deliverables.
   - Do not merge separate experience entries. If the source has multiple work/internship/campus roles, keep each role as a separate `experience[]` item with its own period, role, evidence, and bullets.
   - Generate `项目经历` only when the source explicitly has a project section/project item, or when the user asks to package a real experience as a project. If no project evidence exists, omit `项目经历` instead of fabricating one.
   - For `项目经历.narrative`, require `intro`, at least 3 `process` steps, and `result`.
   - Optional analysis-only fields are allowed: `missing_info`, `evidence_notes`, and `optimization_notes`. They must be shown only in the comparison page and must not appear in the resume body.

9. **Validate, generate, and verify**
   - Run `python scripts/generate_resume.py validate <resume.json>`.
   - Run `python scripts/build_preview.py <resume.json> skills/landing/resume.html skills/landing --base-name <base-name>`.
   - Run `python scripts/verify_skill.py --resume-json <resume.json> --base-name <base-name>`.

## Non-negotiable Hard Rules

These rules are mandatory for Codex, Cursor, or any other agent using this folder. If any rule cannot be satisfied, stop and report the exact failed rule instead of producing a partial or simplified output.

1. Do not create a new one-off resume preview implementation. Reuse and preserve `skills/landing/index.html`, `skills/landing/resume.html`, `skills/landing/comparison.html`, and `scripts/build_preview.py`.
2. Do not remove or rename required DOM/API contracts: `iframe#resume-iframe`, `article#resume`, `input#photo-input`, `.r-section`, `.section-delete`, `triggerPhotoUpload()`, `addEditableSection()`, `addSectionControls()`, `deleteSection()`, `cacheEditedResume()`, `saveEditedResume()`, and `printResume()`.
3. Do not output static-only resume pages. The generated HTML must support browser editing, photo upload, module add/delete, local edit caching, save-as-HTML, and print/PDF export.
4. Do not show `生成后优化建议` or `section#insights` above the resume page. Suggestions and before/after analysis must live only in `comparison.html` / `*_comparison.html`.
5. Do not open preview templates in new tabs from the landing workflow. The landing page must switch templates and comparison content in the same viewer iframe.
6. Do not invent photos, companies, certificates, tools, dates, or quantified results. Missing photos must render a user action to add a photo, not a fake image.
7. Do not use old section titles. `项目经验`, `专业技能`, `资格证书`, `岗位技能`, `技术栈`, `开源贡献`, `个人简介`, `作品集`, and `获奖经历` are forbidden in generated resume content unless the user explicitly asks for a different template. `工作经历` is allowed when the source resume uses it. Use the target template section names: `教育背景`, `工作经历` or `实习经历` as supported by the source, `项目经历` only when supported, `技能特长`, `证书荣誉`, `自我评价`.
8. Do not infer content from bundled sample/demo files. `examples/*`, `output/*`, `skills/landing/*preview*.html`, and `skills/landing/*comparison*.html` are generated/demo artifacts only. They are not the content template and must not be copied into a user's resume.
9. Do not block first-version generation only because optional evidence is missing. Generate from known facts, then put unresolved questions into the comparison page via `missing_info`, `evidence_notes`, or `optimization_notes`.
10. Do not skip validation. Run `python scripts/generate_resume.py validate <resume.json>` before preview generation. After changes, run Python compilation, regenerate previews, and run `python scripts/verify_skill.py --resume-json <resume.json> --base-name <base-name>`.
11. Do not claim the skill works in another agent unless that agent has access to the complete folder, not only `SKILL.md`.

## Content Template Hard Gates

Treat `references/template-schema.md` as the source of truth. `references/original-resume-format.md`, `references/html-resume-template.md`, and `references/comparison-template.md` are legacy references only and must not override the target template.

Generation must fail instead of silently producing output when:

- Any experience item uses `section` equal to `项目经验`.
- The output uses `专业技能`, `资格证书`, `岗位技能`, `技术栈`, `开源贡献`, `个人简介`, `作品集`, or `获奖经历` as resume section titles.
- A `项目经历` item with `narrative` does not include `intro`, at least 3 `process` steps, and `result`.
- Project narrative labels are not rendered exactly as `项目简介：`, `项目过程：`, `①步骤：`, `②步骤：`, `③步骤：`, and `项目成果：`.
- The agent manually edits generated HTML instead of updating JSON plus the reusable templates/scripts.

For Cursor or another non-Codex agent, use this instruction before asking it to work. Replace `<PROJECT_ROOT>` with the absolute path of this complete folder. The other agent must have the whole folder, not only `SKILL.md`.

```text
Read <PROJECT_ROOT>\SKILL.md and <PROJECT_ROOT>\references\template-schema.md first.
Treat "Non-negotiable Hard Rules" and "Preview Editor Contract" as mandatory acceptance criteria.
Use the user's resume source/JSON as the only content source. Do not copy content from examples/*, output/*, or generated *_preview*.html files.
Do not rewrite the preview from scratch. Reuse the existing templates and scripts.
Before preview generation, run: python scripts/generate_resume.py validate <resume.json>
After any change, run scripts/build_preview.py, then run: python scripts/verify_skill.py --resume-json <resume.json> --base-name <base-name>
The verification must pass before claiming the skill output is complete.
```

## Photo and Post-generation Suggestions

Preserve resume photos when source material provides one. Prefer `photo_b64` with a `data:image/...;base64,` value. Also accept `photo`, `photo_path`, `avatar`, or `headshot`; when these fields point to a local JPG/PNG/WebP/GIF/BMP file, `scripts/build_preview.py` must embed it into `photo_b64` before writing static preview HTML. Do not invent or use a placeholder photo when no source photo exists.

Resume preview pages must be directly editable in the browser. They must support editing all resume text, adding a photo, adding a blank module, deleting modules, caching edits locally during the session, saving the edited HTML, and printing/exporting the current edited state to PDF.

Do not show optimization suggestions above the resume paper. Put post-generation analysis in the separate comparison page instead. The comparison page should cover before/after changes, added or strengthened content, missing fields, and next optimization suggestions. The landing page must open both resume previews and the comparison page in the same-page viewer.

## Preview Editor Contract

When another agent updates or regenerates the landing preview, preserve this contract exactly:

- `skills/landing/index.html` owns the same-page viewer. It must load previews into `iframe#resume-iframe` and never require a new browser tab for normal template switching.
- The viewer toolbar must include four in-place theme buttons for `simple`, `business`, `tech`, and `elegant`, plus actions for `补照片`, `加模块`, `保存HTML`, and `打印/PDF`.
- The viewer toolbar must include an entry that opens `demo_comparison.html` in the same iframe for optimization analysis.
- `skills/landing/resume.html` owns resume editing. `article#resume` must be editable with `contenteditable="true"` and all rendered resume text must remain editable after static preview generation.
- Missing photos must render a browser-side `补充证件照` action, not a fake placeholder image. The action must use `input#photo-input` and `triggerPhotoUpload()`.
- Module insertion must use `addEditableSection()` and create an editable `.r-section`. When the user has hovered, clicked, or placed the cursor inside an existing module, the new module should be inserted immediately below that active module instead of always being appended to the end.
- Every `.r-section` must receive a visible `.section-delete` button via `addSectionControls()`. Deleting a module must call `deleteSection()`.
- Edits must be cached with `cacheEditedResume()` using a key derived from name and phone, so switching or refreshing does not immediately lose the user's edits and different resumes do not share stale edits.
- Saving must call `saveEditedResume()` and download the current edited HTML. Printing must export the current edited state.
- `skills/landing/resume.html` must not contain `section#insights` or a `生成后优化建议` panel above the resume. All analysis belongs in `skills/landing/comparison.html`.
- `scripts/build_preview.py` must generate `*_preview_simple.html`, `*_preview_business.html`, `*_preview_tech.html`, `*_preview_elegant.html`, and `*_comparison.html`.

## Preview Pages

The landing page lives at `skills/landing/index.html`.

The reusable preview template lives at `skills/landing/resume.html`.

The reusable comparison template lives at `skills/landing/comparison.html`.

The four static preview pages are:

- `skills/landing/demo_preview_simple.html`
- `skills/landing/demo_preview_business.html`
- `skills/landing/demo_preview_tech.html`
- `skills/landing/demo_preview_elegant.html`
- `skills/landing/demo_comparison.html`

For local browser testing, serve `skills/landing` over HTTP instead of opening files directly:

```bash
python -m http.server 8766 --bind 127.0.0.1 --directory skills/landing
```

Then open `http://127.0.0.1:8766/index.html`.

## Validation

After changing scripts or templates, run:

```bash
python -m py_compile scripts/generate_resume.py
python -m py_compile scripts/build_preview.py
python -m py_compile scripts/verify_skill.py
python scripts/verify_skill.py --resume-json examples/demo_resume.json --base-name demo
```

For generated HTML, verify all embedded scripts parse and then open the pages in a browser. Check:

- No console errors.
- Four theme buttons work.
- The landing page opens each static preview page.
- The landing page can switch among the four resume styles inside the same viewer.
- The landing page opens the comparison page inside the same viewer.
- Resume preview pages allow direct text editing, photo upload, module insertion, module deletion, local edit caching, edited HTML saving, and PDF export.
- Static preview pages retain `contenteditable="true"`, `section-delete`, `triggerPhotoUpload`, `addEditableSection`, `saveEditedResume`, and `cacheEditedResume`.
- Static preview pages do not contain `id="insights"`.
- The generated resume includes `教育背景`, source-supported `工作经历` or `实习经历`, optional `项目经历` when evidence exists, `技能特长`, `证书荣誉`, and `自我评价`.
- Project experience includes `项目简介 / 项目过程 / ①步骤 / ②步骤 / ③步骤 / 项目成果`.
- The comparison page reports missing photo or uncertain fields when applicable.
- If a source photo exists, it is embedded and visible in the resume header; if no source photo exists, no fake photo is shown and the preview offers a browser-side `补照片` action.

## Content Safety

Do not invent companies, certificates, tools, dates, or quantified results that are not supported by the source material. When evidence is weak, write with conservative wording such as `了解`, `掌握基础`, `参与`, or `协助`.
