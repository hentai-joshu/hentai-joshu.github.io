# 中医学（研）· 期末复习

在线阅读 / 自测网站（纯静态单页 + PWA，可安装到手机桌面、离线使用）。
正式地址：https://hentai-joshu.github.io/ （GitHub Pages，本仓库 main 分支根目录发布）

- `index.html`：整站内容（目录、14 次课笔记全文、138 张自测卡、搜索、夜间模式）
- `manifest.webmanifest`、`sw.js`、`icon-*.png`：PWA 安装与离线缓存
- `build_site.py`：生成脚本（读取本机 14 份课程笔记 `总结.md` 重新生成 `index.html`）
- `fzbio/`：发育生物学复习站，地址 https://hentai-joshu.github.io/fzbio/ （与中医站互相有跳转按钮，PWA 各自独立）
