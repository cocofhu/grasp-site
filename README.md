# Grasp 主页与概念图解

独立的 GitHub Pages 站点。`docs/` 是发布目录，包含从 [Grasp 原仓库](https://github.com/cocofhu/grasp) 构建的主页、帮助中心和额外的概念图解。原站源代码版本记录在 `docs/upstream-revision.json`。

`data/questions.json` 保存审阅稿 v2 的 500 组问答。`data/topics.json` 定义站点上按概念浏览的目录。新增图解时，将最终 WebP 放入制作目录的 `images/`，原画放入 `artwork/`。运行 `scripts/prepare-art.cjs` 生成预览，再用 `scripts/assemble.py --assets <制作目录>` 更新静态页面。前者需要 Node.js 和 Sharp，可用 `GRASP_SHARP_MODULE` 指定本地模块。`python3 scripts/verify.py` 检查目录、内容和配图。

英文版使用对应的 `/en/concepts/` 路径。译文按内容编号保存在 `data/english/`，英文图解用同一张原画排版，成稿放入制作目录的 `images/en/`。`python3 scripts/verify.py --complete` 要求两个语言版本都有完整的 500 个概念、说明和对应图片。

要同步上游主页，先更新本地 Grasp `main`，再用 `BASE_PATH=/grasp-site/ npm run build` 构建原仓库的 `docs/public/`。将路径和原仓库提交哈希分别传给 `scripts/assemble.py` 的 `--upstream` 和 `--revision`。站点仍从本仓库的 `main` 分支 `docs/` 目录部署。
