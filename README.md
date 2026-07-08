# Resume Optimizer Combined Release

一个用于中文简历优化、校验和可编辑 HTML 预览生成的本地 skill 项目。它围绕固定中文简历结构生成内容，并提供四套预览风格、同页切换、对比分析页、照片补充、模块增删、浏览器内编辑、保存 HTML 和打印/PDF 导出能力。

## 功能特性

- 按固定栏目生成中文简历：教育背景、实习经历、项目经历、技能特长、证书荣誉、自我评价。
- 支持四套预览主题：简约、商务、科技、优雅。
- 支持同页 iframe 预览，不需要打开新标签页。
- 支持浏览器内直接编辑简历文本、补充证件照、添加模块、删除模块。
- 支持保存当前编辑版 HTML、打印或导出 PDF。
- 支持优化对比页，展示信息缺口、证据链检查和下一步优化建议。
- 内置验证脚本，检查模板契约、生成文件、DOM/API 契约和内联脚本语法。

## 目录结构

```text
.
├── SKILL.md
├── examples/
│   ├── demo_resume.json
│   ├── demo_raw.txt
│   └── README.md
├── references/
│   ├── template-schema.md
│   ├── jd-analysis-rules.md
│   ├── audit-checklist.md
│   ├── red-flags.md
│   ├── value-extraction.md
│   └── star-rewrite-guide.md
├── scripts/
│   ├── generate_resume.py
│   ├── build_preview.py
│   └── verify_skill.py
├── skills/landing/
│   ├── index.html
│   ├── resume.html
│   ├── comparison.html
│   └── demo_*.html
└── docs/
    ├── images/
    ├── 操作手册.md
    └── agent-prompt.md
```

## 快速开始

需要 Python 3.9+。如果要运行完整校验，建议本机也安装 Node.js，用于检查 HTML 内联脚本语法。

```bash
cd <PROJECT_ROOT>
python scripts/generate_resume.py validate examples/demo_resume.json
python scripts/build_preview.py examples/demo_resume.json skills/landing/resume.html skills/landing --base-name demo
python scripts/verify_skill.py --resume-json examples/demo_resume.json --base-name demo
```

Windows / PowerShell 用户也可以直接运行发布检查脚本，避免手动处理中文编码和 `rg` 转义：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\check_release.ps1
```

启动本地预览服务：

```bash
python -m http.server 8766 --bind 127.0.0.1 --directory skills/landing
```

浏览器打开：

```text
http://127.0.0.1:8766/index.html
```

## JSON 输入

简历 JSON 的结构以 `references/template-schema.md` 为准。核心字段包括：

- `name`、`phone`、`email`、`birthplace`、`birth_date`
- `education`
- `experience`
- `skills`
- `certificates`
- `self_evaluation`
- `missing_info`
- `evidence_notes`
- `optimization_notes`

其中 `missing_info`、`evidence_notes`、`optimization_notes` 只进入对比页，不进入简历正文。

## 内容生成原则

- 只使用用户提供的简历、材料和 JD。
- 不从 `examples/*` 或生成出的 `*_preview_*.html` 抄内容。
- 不编造照片、公司、证书、工具、日期或量化结果。
- 信息缺失时先基于已知事实生成保守版本，再把待确认问题放入对比页。
- 技能、工具、证书和结果需要能在原文、教育、实习、项目或证书中找到证据；证据弱时降级表达。

## 使用其他 Agent

把完整项目目录交给 Cursor、Codex 或其他 agent，然后让它先读：

- `SKILL.md`
- `references/template-schema.md`

推荐提示词见 `docs/agent-prompt.md`。

## 截图

以下截图来自本地预览服务现场生成的 demo 页面，示例姓名、电话、邮箱、学校和项目均为虚构数据。

### 首页

![首页](docs/images/landing.png)

### 简历预览

![简历预览](docs/images/resume-preview.png)

### 优化对比

![优化对比](docs/images/comparison.png)

### 风格选择

![风格选择](docs/images/style-selection.png)

### 对比详情

![对比详情](docs/images/comparison-details.png)

### 打印/PDF 预览

![打印预览](docs/images/print-preview.png)

## 许可

默认使用 MIT License。见 `LICENSE`。
