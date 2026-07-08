# Agent 使用提示词

把下面这段发给 Cursor、Codex 或其他 agent。使用前把 `<PROJECT_ROOT>` 替换为本机项目目录的绝对路径。

```text
你现在要使用本地简历优化 skill。

项目目录：<PROJECT_ROOT>

请先完整阅读：
1. <PROJECT_ROOT>\SKILL.md
2. <PROJECT_ROOT>\references\template-schema.md

如果我要你根据 JD 优化，还要阅读：
- <PROJECT_ROOT>\references\jd-analysis-rules.md
- <PROJECT_ROOT>\references\audit-checklist.md
- <PROJECT_ROOT>\references\red-flags.md
- <PROJECT_ROOT>\references\value-extraction.md
- <PROJECT_ROOT>\references\star-rewrite-guide.md

硬性要求：
- 只能使用我提供的简历原文、JSON、补充材料和 JD。
- 不要从 examples/*、output/*、skills/landing/*preview*.html 或 demo 页面复制内容。
- 不要新写一套预览页，必须复用 skills/landing/index.html、skills/landing/resume.html、skills/landing/comparison.html 和 scripts/build_preview.py。
- 不要删除或重命名 iframe#resume-iframe、article#resume、input#photo-input、.r-section、.section-delete、triggerPhotoUpload()、addEditableSection()、addSectionControls()、deleteSection()、cacheEditedResume()、saveEditedResume()、printResume()。
- 不要编造照片、公司、证书、工具、日期或量化结果。
- 信息不完整时，先基于已知事实生成保守第一版；把待确认问题写入 missing_info，把证据不足写入 evidence_notes，把后续优化写入 optimization_notes。
- missing_info、evidence_notes、optimization_notes 只能出现在对比页，不能进入简历正文。
- 项目经历必须按 STAR/产物导向重写，项目过程至少 3 步，每步包含动作、方法/工具、产物。

完成后必须运行：
python scripts/generate_resume.py validate <resume.json>
python scripts/build_preview.py <resume.json> skills\landing\resume.html skills\landing --base-name <base-name>
python scripts\verify_skill.py --resume-json <resume.json> --base-name <base-name>

只有验证通过后，才可以告诉我任务完成。
```

本机常用示例：

```text
<PROJECT_ROOT> = E:\resume-optimizer-combined-release
```
