# Grasp 主页与概念图解

独立的 GitHub Pages 站点。`docs/` 是发布目录，包含从 [Grasp 原仓库](https://github.com/cocofhu/grasp) 构建的主页、帮助中心和额外的概念图解。原站源代码版本记录在 `docs/upstream-revision.json`。

`data/questions.json` 保存审阅稿 v2 的 500 组问答，`data/topics.json` 定义按概念浏览的目录。`data/comics/` 保存每篇漫画的中英文标题、对白、替代文字及日志或界面证据。两种语言共用分镜原画，页面上的对白和日志可以选择和复制。

每格的气泡随画面里的说话人定位。`data/lettering.json` 中的 `faces` 用原图百分比记录脸部的左、上、右、下边界，`voices` 按对白顺序引用对应的脸部。画外音用 `-1` 引用该角色的头像特写。`keep` 可以标出需要看清的操作和道具，`spots` 可以指定气泡中心的首选位置。桌面和手机共用这些标记，排版时按当前语言的实际字宽换行。

编号漫画以 `NNN.png` 保存 2×2 原画。运行 `node scripts/prepare-panels.cjs <制作目录> <原画目录> <分镜目录> <编号…>` 裁出四格 WebP。脚本需要 Sharp，可用 `GRASP_SHARP_MODULE` 指定本地模块。运行 `python3 scripts/assemble.py --panels <分镜目录>` 刷新页面。对白变化后，可用 `scripts/prepare-chinese-font.py` 与完整的 IBM Plex Sans SC 源字体更新字体子集。

英文版使用 `/en/concepts/` 路径，常规答案译文保存在 `data/english/`。把排好对白的整页图片放进 `zh/`、`en/`（编号篇用 `grasp-NNN.webp`，开篇用对应的 `q-*.png`），再运行 `python3 scripts/assemble.py --sheets <图片目录>` 即可更新原有单图链接。`python3 scripts/verify.py` 核对中英文分镜、正文和链接。`--complete` 校验 500 组单图及问答，`--all-comics` 要求 500 个概念都有完整双语分镜。

要同步上游主页，先更新本地 Grasp `main`，再用 `BASE_PATH=/grasp-site/ npm run build` 构建原仓库的 `docs/public/`。将路径和原仓库提交哈希分别传给 `scripts/assemble.py` 的 `--upstream` 和 `--revision`。站点仍从本仓库的 `main` 分支 `docs/` 目录部署。
