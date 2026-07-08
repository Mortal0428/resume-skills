# 对比版本HTML模板

# Deprecated reference - comparison rules only

This file is retained for comparison-page ideas only. It must not provide resume section names.
Current resume section names come only from `references/template-schema.md`: `教育背景`, `实习经历`,
`项目经历`, `技能特长`, `证书荣誉`, `自我评价`.

## 用途
在完成简历优化后，自动对比原版和优化版，生成 side-by-side 对比HTML文件，供用户直观查看修改前后的差异。

## 对比维度

逐模块对比以下内容：
1. **教育背景**：学校、专业、学历、时间段、主修课程
2. **实习经历/项目经历**：每个 bullet 逐条对比
3. **技能特长**：技能列表对比
4. **自我评价**：如有则对比

## 颜色标注规则

| 颜色 | 含义 | 背景色 | 使用场景 |
|------|------|--------|----------|
| 红色 | 被删除的内容 | #ffe0e0 | 原版有但优化版删除了 |
| 黄色 | 被修改的内容 | #fff3cd | 原版和优化版都有但文字不同 |
| 绿色 | 新增的内容 | #d4edda | 优化版新增的、原版没有的 |
| 灰色 | 未变化 | 无特殊背景 | 两边完全一致的内容 |

## HTML结构

`html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{姓名} - 简历修改对比</title>
<style>
  body { font-family: "Microsoft YaHei", sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
  .container { max-width: 1400px; margin: 0 auto; }
  h1 { text-align: center; color: #333; margin-bottom: 10px; }
  .legend { text-align: center; margin-bottom: 20px; font-size: 14px; }
  .legend span { margin: 0 12px; padding: 3px 10px; border-radius: 3px; font-weight: 600; }
  .legend .del { background: #ffe0e0; color: #c0392b; }
  .legend .mod { background: #fff3cd; color: #856404; }
  .legend .add { background: #d4edda; color: #155724; }
  .legend .same { background: #f0f0f0; color: #666; }
  .diff-table { width: 100%; border-collapse: collapse; background: white; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }
  .diff-table th { background: #2c3e50; color: white; padding: 10px; font-size: 14px; }
  .diff-table td { padding: 8px 12px; border-bottom: 1px solid #eee; font-size: 13px; vertical-align: top; line-height: 1.6; }
  .diff-table tr.section-header td { background: #ecf0f1; font-weight: 700; font-size: 14px; }
  .del { background: #ffe0e0; }
  .mod { background: #fff3cd; }
  .add { background: #d4edda; }
  .stats { text-align: center; margin-top: 16px; font-size: 13px; color: #666; }
</style>
</head>
<body>
<div class="container">
  <h1>{姓名} - 简历修改对比</h1>
  <div class="legend">
    <span class="del">删除内容</span>
    <span class="mod">修改内容</span>
    <span class="add">新增内容</span>
    <span class="same">未变化</span>
  </div>
  <table class="diff-table">
    <thead>
      <tr><th width="15%">模块</th><th width="42%">原版（优化前）</th><th width="42%">优化版（优化后）</th></tr>
    </thead>
    <tbody>
      <!-- 动态生成对比行 -->
    </tbody>
  </table>
  <div class="stats">共对比 {N} 个模块，{X} 处修改，{Y} 处新增，{Z} 处删除</div>
</div>
</body>
</html>
`

## 对比生成规则

1. 逐模块对比，每个模块一行（section-header行标注模块名）
2. 同一模块内的每个bullet逐条对比
3. 如果原版和优化版的某个字段完全一致，标记为灰色（未变化）
4. 如果原版有但优化版删除了，标记为红色（删除）
5. 如果两边都有但内容不同，标记为黄色（修改），并在优化版列显示新内容
6. 如果优化版新增了内容，标记为绿色（新增）
7. 对比粒度精确到每个bullet级别，不要整段对比

## 输出规范
- 文件名：<姓名>_对比_<目标岗位>.html
- 输出路径：与简历文件同目录
- 提醒用户用浏览器打开查看修改前后差异
