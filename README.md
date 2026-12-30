# 温习 · 三科复习站

同一套模板、互不干扰的三个静态复习站（纯静态 PWA，可离线、可加手机主屏幕）：

| 科目 | 网址 | 目录 | 存储标识 `id` | 旧进度来源 `legacy` | 缓存前缀 `cache` |
|---|---|---|---|---|---|
| 中医学（研） | https://hentai-joshu.github.io/ | 根目录 | `tcm` | `zy` | `zymed` |
| 发育生物学 | https://hentai-joshu.github.io/fzbio/ | `fzbio/` | `fzbio` | `fzbio` | `fzbio` |
| 临床营养学（研） | https://hentai-joshu.github.io/nutrition/ | `nutrition/` | `nutrition` | `lcyn` | `lcyn` |

每个科目的 `index.html` 都是自包含单文件（数据、样式、插画内联），各自注册 `sw.js`，
只缓存本目录的 `index.html`、manifest 和图标，只清理自己 `cache` 前缀的旧缓存，互不串页。

## 目录结构

- `courses.json`：课程清单（`id`、`title`、`path`、`legacy`、`cache`、`art` 插画名：ginkgo / pear / embryo）。新增课程就是在这里加一条，再补一个 `content/<id>.json`。
- `content/<id>.json`：题库与笔记内容（题库源文件，可直接编辑）。
  - `chapters`：`[{n, title, points: [[问题, 答案]], notes: [{id, title, html}]}]`
  - `cards`：`[{id, ch, q, a, ref, legacy, rank, choices?}]`；`choices` 第一个元素是正确答案（前端自动打乱顺序），无 `choices` 则为回忆题。
  - `legacy`：旧版「已掌握」序号数组，用于首次打开时迁移老进度（只读旧键，不改写、不删除）。
  - `ref`：对应笔记小节 `id`，「查笔记」据此定位并摘录相关段落。
- `past/<id>.json`（可选，历年题题库）：存在时该科自动多出「历年题」页签、高频必练、优先题榜、按班级/来源筛选与原卷汇编；卡片可另带 `choices`（第 0 项为正确答案）作为三选一历年题。格式与校验见 `build_site.py` 的 `load_past()` 及 `past/nutrition.json`。
- `tools/`：生成 `content/` 与 `past/` 的复现脚本（历年题由 CC98 检索结果与课程笔记交叉校订生成）。
- `ui/`：共用模板与逻辑。
  - `page.template.html` 页面骨架；`study.css` 样式；`review.js` 复习调度与旧进度迁移；`study.js` 界面交互；`sw.template.js` 离线缓存。
  - `ginkgo.webp` / `pear.webp` / `embryo.webp` 为各科插画，`icon-*.png` 为图标。
- `build_site.py`：仅用 Python 标准库，把模板 + `ui/` + `content/` 渲染成三科各自的静态文件，并按文件哈希生成 `sw.js` 缓存版本号。
- 构建产物：`index.html`、`sw.js`、`manifest.webmanifest`、`icon-*.png`（根目录、`fzbio/`、`nutrition/`）。

## 日常修改与上线

```bash
# 改题库：直接编辑 content/<id>.json（或先改原始笔记后重跑导入脚本）
# 改界面：编辑 ui/ 下的模板、样式或脚本
python3 -B build_site.py          # 生成全部三站（本机用系统 python3 即可）
./更新上线.sh "提交说明"           # 重新构建 -> 提交 -> 推送 main（本机脚本，不入库）
```

- 只重新生成一个单科到指定目录：`python3 -B build_site.py --course nutrition --out <目录>`。
- 内容没变不会重写文件，因此未修改的科目 `sw.js` 哈希不变，不会触发旧页面更新。

## 学习数据与进度

- 新进度存于本机 `localStorage` 键 `wenxi:1:<id>`；主题 `wenxi:theme`、字号 `wenxi:font` 三科共享。
- 首次打开会自动读取旧键 `<legacy>_known`（`tcm`/`nutrition` 为 `{序号:1}`，`fzbio` 为 `[序号]`），映射到 `legacy` 字段对应的题目，标为已掌握一次并安排 3 天后复习；旧键保留不动。
- 间隔复习阶梯为 1 / 1 / 3 / 7 / 14 / 30 / 60 天；答错进「错题」，同轮稍后重现，隔天独立答对才移出。作答前点过「查笔记」的本轮题，自评「记住了」也按「有点模糊」计。
- 想清空某科进度：在该站控制台执行 `localStorage.removeItem('wenxi:1:<id>')` 后刷新（不会影响旧键）。

## 历史内容导入脚本

## 新增课程与历年题标准流程

给后续 agent 看的完整规范（含 localStorage 进度隔离、CC98 搜题与平行班去重、`content/` 与 `past/` 契约、本地/线上验证规则）见仓库根目录的 `新增课程指南.md`。

把旧版三站 HTML 与笔记转成 `content/*.json` 的一次性导入脚本保留在
`/Volumes/mly/Documents/学习/大四上/临床营养学/复习站点/编辑/importer.py`（依赖本机 lxml 虚拟环境）。
日常改题直接改 `content/*.json` 即可，不必重跑它。
