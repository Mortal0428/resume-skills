# Deprecated reference - do not use as generation template

This file documents an older HTML shape. It must not override `references/template-schema.md`,
`skills/landing/index.html`, `skills/landing/resume.html`, `skills/landing/comparison.html`, or
`scripts/build_preview.py`. For current generation, use the target template and the preview
editor contract from `template-schema.md`.

# HTML简历模板

## JSON数据结构

完整JSON字段说明：
- name（必填）：姓名，显示在header左侧大号加粗
- phone（必填）：手机号
- email（必填）：邮箱
- photo（可选）：证件照绝对路径，支持JPG/PNG，空字符串则不显示照片
- objective（必填）：求职意向
- theme（可选）：简历风格，可选值：simple(默认)、business、tech
- education（必填）：支持单个对象或数组格式
  - 单个对象（旧格式）：直接放一个education对象
  - 数组格式（新格式）：放一个education数组，支持多段教育经历（如大专+本科）
  - 每个对象字段：school、school_tag（可选，211/985）、major、degree、period、gpa（可选）、courses（数组）
- experience（必填）：数组，每项包含 section/company/role/period/bullets
  - bullets 中每项有 label（加粗前缀）和 text（描述内容）
- skills（必填）：数组，每项有 label（能力类别）和 text（能力描述）
- self_evaluation（可选）：纯文本字符串

### 教育经历示例

单个教育（旧格式）：
"education": {"school": "XX大学", "major": "软件工程", "degree": "本科", "period": "2020-2024"}

多段教育（新格式）：
"education": [
  {"school": "XX大学", "major": "软件技术", "degree": "大专", "period": "2018-2021"},
  {"school": "YY大学", "major": "软件工程", "degree": "本科", "period": "2021-2025"}
]

## 主题风格

| 主题名 | 适用场景 | 特点 |
|--------|----------|------|
| simple | 通用岗位 | 简约留白，适中排版 |
| business | 金融/咨询 | 紧凑经典，深蓝色调 |
| tech | 工程师/AI | 暗色背景，卡片式布局 |

切换主题仅改变视觉呈现，不影响简历内容。通过 --theme 参数指定。

## 页面布局

采用 flex 布局，左侧信息 + 右侧证件照（如有）。
每个 section 有独立的 section-title 标题。
内容通过 JS Auto-Scale 保证单页。

## CSS参数
| 参数 | 值 |
|------|------|
| 字体 | PingFang SC / Microsoft YaHei / Source Han Sans SC |
| 正文字号 | 13px |
| 全局行高 | 1.55 |
| 主色 | #1a1a1a（标题、姓名） |
| 正文色 | #333 |
辅助色 | #555 / #888（公司名、日期） |
| 分隔线 | 1px solid #ddd |
| Header下边线 | 1.5px solid #2c3e50 |
| 页面容器内边距 | 18mm上 / 20mm左右 / 14mm下 |
| 证件照尺寸 | 108x144px |

## JS Auto-Scale
页面加载后检测内容高度，若超出 A4 可用区域（297mm - 上下边距），则等比缩放 transform: scale()。

## CLI用法
python scripts/generate_resume.py read FILE                    # 读取简历
python scripts/generate_resume.py build JSON OUT               # 生成HTML
python scripts/generate_resume.py build JSON OUT --theme tech  # 生成HTML（指定主题）
python scripts/generate_resume.py export JSON OUT              # 导出JSON

## Elegant优雅风格

| 主题名 | 适用场景 | 特点 |
|--------|----------|------|
| elegant | 创意/设计 | 深紫渐变背景，玫瑰金点缀色，高端质感 |

### elegant 风格CSS参数
| 参数 | 值 |
|------|------|
| 背景 | 线性渐变 #fefefe → #faf5ff |
| 标题色 | #1e1b4b |
| 主题色 | #7c3aed（紫色） |
| 分隔线 | 1px solid #7c3aed |
| Header下边线 | 2px solid #7c3aed |

### CLI追加用法
python scripts/generate_resume.py build JSON OUT --theme elegant  # 生成HTML（优雅主题）
