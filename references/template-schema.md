# 目标中文简历内容模板规范

## 模板来源

基于固定中文简历模板提取。生成内容必须优先匹配该模板的栏目顺序、项目写法和 bullet 形式。模板来源文件名已在开源版本中匿名化，避免误泄露个人信息。

## 栏目顺序

1. 姓名
2. 出生年月 + 联系电话
3. 籍贯 + 邮箱
4. 教育背景
5. 实习经历
6. 项目经历
7. 技能特长
8. 证书荣誉
9. 自我评价

不要把 `技能特长` 写成 `专业技能`，不要把 `证书荣誉` 写成 `资格证书`。除非原始材料明确有校园经历，否则不要强行生成 `校园经历`。

## 内容格式

```text
姓名
出生年月：xxxx.xx                              联系电话：xxxxxxxxxxx
籍       贯：xx省xx市                          邮       箱：xxx@example.com

教育背景
时间                                           学校名称                                                                  专业  <学历>
• 主修课程：课程1，课程2，课程3。
• 奖项荣誉：奖项1，奖项2。（可选）

实习经历
时间                                           公司名称                                                                  职位
• 子标题：动作 -> 产物 -> 结果/影响。
• 子标题：动作 -> 产物 -> 结果/影响。

项目经历
时间                                           项目名称                                                                  角色
• 项目简介：一句话说明项目背景、对象和目标。
• 项目过程：
①步骤名称：使用什么方法/工具，完成什么动作，形成什么产物。
②步骤名称：使用什么方法/工具，完成什么动作，形成什么产物。
③步骤名称：使用什么方法/工具，完成什么动作，形成什么产物。
• 项目成果：量化结果、交付结果或可验证影响。

技能特长
• 能力类别：具体能力描述。

证书荣誉
• 证书/奖项名称

自我评价
• 维度：具体描述。
```

## JSON 字段

### 顶层字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| name | string | 是 | 姓名 |
| birth_date | string | 否 | 出生年月，如 `2003.04` |
| phone | string | 否 | 联系电话 |
| birthplace | string | 否 | 籍贯 |
| email | string | 否 | 邮箱 |
| photo_b64 | string | 否 | 证件照 base64，需以 `data:image` 开头 |
| photo / photo_path / avatar / headshot | string | 否 | 证件照来源兼容字段；本地图片路径必须在生成静态 HTML 前转换为 `photo_b64` |
| objective | string | 否 | 求职意向，仅用于分析，不在目标模板头部展示 |
| education | array/object | 是 | 教育背景 |
| experience | array | 是 | 实习经历、项目经历等 |
| skills | array | 是 | 技能特长 |
| certificates | array | 否 | 证书荣誉 |
| self_evaluation | string/array | 否 | 自我评价；可为一段文字，也可为 `{label,text}` 数组 |
| missing_info | array | 否 | 信息缺口/待用户确认问题；只进入对比页，不进入简历正文 |
| evidence_notes | array | 否 | 证据链不足说明；只进入对比页，不进入简历正文 |
| optimization_notes | array | 否 | 下一步优化建议；只进入对比页，不进入简历正文 |

### education[]

| 字段 | 类型 | 说明 |
|---|---|---|
| school | string | 学校名称 |
| major | string | 专业 |
| degree | string | 学历 |
| period | string | 时间段 |
| courses | array | 主修课程 |
| honors | string | 奖项荣誉，可选 |

### experience[]

| 字段 | 类型 | 说明 |
|---|---|---|
| section | string | 必须使用受源简历支持的栏目名，如 `工作经历`、`实习经历`、`项目经历`、`校园经历` 等 |
| company | string | 公司名或项目名 |
| role | string | 职位或角色 |
| period | string | 时间段 |
| bullets | array | 实习经历优先使用 `{label,text}` bullet |
| narrative | object | 项目经历优先使用 `项目简介/项目过程/项目成果` |

### narrative

| 字段 | 类型 | 说明 |
|---|---|---|
| intro | string | 项目简介 |
| process | array | 项目过程步骤 |
| result | string | 项目成果 |

### process[]

| 字段 | 类型 | 说明 |
|---|---|---|
| step | string | 步骤名称，如 `资产梳理` |
| desc | string | 步骤描述 |

## 渲染规则

- 栏目顺序默认优先为：教育背景 -> 工作经历/实习经历 -> 项目经历（仅有证据时） -> 校园经历 -> 技能特长 -> 证书荣誉 -> 自我评价。
- `experience.section = "实习经历"` 时，默认使用 bullet：`• 子标题：描述`。
- `experience.section = "项目经历"` 且存在 `narrative` 时，必须渲染为：
  - `• 项目简介：...`
  - `• 项目过程：`
  - `①步骤：...`
  - `②步骤：...`
  - `③步骤：...`
  - `• 项目成果：...`
- bullet 符号统一使用 `•`。
- 项目过程编号优先使用 `①②③`。
- 缺少证据的技能应写成 `了解/掌握基础/参与/协助`，不要编造公司、证书、工具或结果。
- 缺少信息时先用已知事实生成一版简历，不得编造；把待确认问题写入 `missing_info` 并展示在对比页。
- 技能、工具、证书和成果必须有原文、教育、实习、项目或证书支撑；证据不足时写入 `evidence_notes`，并在简历正文中降级表达。
- 项目经历的 3 个过程步骤应符合 STAR/产物导向质量门槛：动作 + 方法/工具 + 产物；缺结果时写真实交付物，并把上线/使用对象/量化结果写入待确认。
- 有来源照片时必须渲染在简历头部右侧；没有来源照片时不要显示占位图。
- 简历预览页必须支持浏览器内直接编辑全部简历文字、补充照片、添加空白模块、删除模块、本地缓存编辑状态、保存编辑版 HTML、导出当前编辑状态 PDF。
- `生成后优化建议` 不放在简历预览页上方，必须进入独立的优化对比页；对比页用于展示优化前后差异、已增加/强化内容、缺少内容和下一步优化建议。

## 浏览器编辑器契约

其他 agent 生成或修改页面时必须保留以下契约，不能只生成静态展示页：

| 项目 | 必须保留 |
|---|---|
| 同页预览 | `index.html` 使用 `iframe#resume-iframe` 打开四个模板和对比页 |
| 风格切换 | viewer 工具栏保留 `简约/商务/科技/优雅` 四个按钮，点击后同页切换 iframe |
| 全文编辑 | `resume.html` 的 `article#resume` 必须有 `contenteditable="true"` |
| 补照片 | 保留 `input#photo-input`、`triggerPhotoUpload()`、缺照片时的 `补充证件照` 入口 |
| 加模块 | 保留 `addEditableSection()`，新增 `.r-section` 后可以继续编辑；若鼠标、点击或选区位于某模块内，应插入到该模块下方，而不是固定追加到末尾 |
| 删模块 | 每个 `.r-section` 必须由 `addSectionControls()` 添加可见 `.section-delete` 按钮，点击调用 `deleteSection()` |
| 自动缓存 | 输入、补照片、加模块、删模块后调用 `cacheEditedResume()`，缓存 key 必须按姓名和电话隔离 |
| 保存导出 | 保留 `saveEditedResume()` 下载当前编辑版 HTML，`printResume()` 导出当前编辑状态 PDF |
| 对比页 | `comparison.html` / `*_comparison.html` 独立展示优化前后对比、缺少内容、下一步优化建议 |
| 禁止项 | 简历预览页不得再放 `section#insights` 或 `生成后优化建议` 面板 |

## 强规则与失败条件 / Hard Rules and Failure Conditions

以下规则是验收门槛，不是建议。任何 agent 无法满足时必须停止并说明原因，不能交付降级版：

1. 不允许只生成静态简历 HTML；必须保留浏览器内编辑、补照片、加模块、删模块、保存 HTML、打印/PDF。
2. 不允许绕过 `skills/landing/resume.html`、`skills/landing/index.html`、`skills/landing/comparison.html` 自行重写另一套页面。
3. 不允许删除或改名核心 DOM/函数：`iframe#resume-iframe`、`article#resume`、`input#photo-input`、`.r-section`、`.section-delete`、`triggerPhotoUpload()`、`addEditableSection()`、`addSectionControls()`、`deleteSection()`、`cacheEditedResume()`、`saveEditedResume()`、`printResume()`。
4. 不允许在简历预览页恢复 `section#insights` 或 `生成后优化建议` 面板；优化建议必须只在对比页。
5. 不允许主页面点击模板后新开浏览器标签页；必须在同页 viewer iframe 中切换。
6. 不允许用假照片、假证书、假公司、假数据填补缺失信息。
7. 每次修改后必须重新运行 `scripts/build_preview.py`，并验证四个 `*_preview_*.html` 与 `*_comparison.html` 同时生成。
8. 验证必须检查生成页仍包含 `contenteditable="true"`、`section-delete`、`triggerPhotoUpload`、`addEditableSection`、`cacheEditedResume`、`saveEditedResume`，并且不包含 `id="insights"`。

## Cross-agent Content Gate

Agents such as Cursor must treat this file as the only content template authority.
Generated preview HTML files and root sample files are demo artifacts, not source templates.

## Experience Section Preservation

- Preserve the source resume's experience section type when it is explicit.
- If the source says `实习经历`, generated JSON must use `experience[].section = "实习经历"`.
- If the source says `工作经历`, generated JSON must use `experience[].section = "工作经历"`.
- `校外经历`, `校外工作经历`, `在校工作经历`, internships, part-time work, and employment are experience entries. Do not move them into `项目经历` unless the source explicitly labels them as a project or the user asks to package a real experience as a project.
- Keep every separate source role as a separate `experience[]` item. Do not merge multiple work, internship, campus, or activity entries into one item.
- Generate `项目经历` only when the source has an explicit project/project-experience section or project item. If no project evidence exists, omit `项目经历`; do not fabricate a project section to satisfy the template.
- `项目经历.narrative` is still subject to the STAR/project gate: it requires `intro`, at least three `process` steps, and `result`.

Fail generation when any of these appear as resume section titles or JSON section names:

- `项目经验`
- `专业技能`
- `资格证书`
- `岗位技能`
- `技术栈`
- `开源贡献`
- `个人简介`
- `作品集`
- `获奖经历`

Required replacements are:

- `项目经验` -> `项目经历`
- `专业技能` / `岗位技能` / `技术栈` -> `技能特长`
- `资格证书` / `获奖经历` -> `证书荣誉`
- `个人简介` -> `自我评价`

For `项目经历` with `narrative`, require `intro`, at least three `process` steps, and `result`.
Render the labels exactly as `项目简介：`, `项目过程：`, `①步骤：`, `②步骤：`, `③步骤：`, and `项目成果：`.
