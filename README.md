# 中医学（研）· 期末复习

在线阅读 / 自测网站（纯静态单页 + PWA，可安装到手机桌面、离线使用）。
正式地址：https://hentai-joshu.github.io/ （GitHub Pages，本仓库 main 分支根目录发布）

- `index.html`：整站内容（目录、14 次课笔记全文、138 张自测卡、搜索、夜间模式）
- `manifest.webmanifest`、`sw.js`、`icon-*.png`：PWA 安装与离线缓存
- `build_site.py`：生成脚本（读取本机 14 份课程笔记 `总结.md` 重新生成 `index.html`）
- `fzbio/`：发育生物学复习站，地址 https://hentai-joshu.github.io/fzbio/ （与中医站互相有跳转按钮，PWA 各自独立）

## 三站合并目录（2026-12-29 更新）

- 中医学（研）：https://hentai-joshu.github.io/ （根目录，缓存前缀 `zymed-`）
- 发育生物学：https://hentai-joshu.github.io/fzbio/ （缓存前缀 `fzbio-`）
- 临床营养学（研）：https://hentai-joshu.github.io/nutrition/ （缓存前缀 `lcyn-`）

三站顶栏互放跳转图标（🌿 中医 / 🧬 发育 / 🥗 营养）。中医 `build_site.py` 与根 `sw.js` 已忽略 `/fzbio/` 与 `/nutrition/` 路径；各站只清理自己的缓存前缀，自测进度 localStorage 也相互独立。

营养站源码与生成脚本保留在 `/Volumes/mly/Documents/学习/大四上/临床营养学/复习站点/build_site.py`，线上同步用：
`python3 <该路径> --out /Users/maliyang/zy-review-pages/nutrition`
