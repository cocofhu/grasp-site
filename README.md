# Grasp 主页与概念图解

独立的 GitHub Pages 站点。`docs/` 是发布目录，包含从 [Grasp 原仓库](https://github.com/cocofhu/grasp) 构建的主页、帮助中心和额外的概念图解。原站源代码版本记录在 `docs/upstream-revision.json`。

`data/questions.json` 保存审阅稿 v2 的 500 组问答。新增题卡时，将最终 WebP 放入制作目录的 `images/`，原画放入 `artwork/`。运行 `scripts/prepare-art.cjs` 生成预览，再用 `scripts/assemble.py --assets <制作目录>` 更新题库和静态页面。前者需要 Node.js 和 Sharp，可用 `GRASP_SHARP_MODULE` 指定本地模块。`python3 scripts/verify.py` 检查成稿、题页和配图进度。

要同步上游主页，先更新本地 Grasp `main`，再用 `BASE_PATH=/grasp-site/ npm run build` 构建原仓库的 `docs/public/`。将路径和原仓库提交哈希分别传给 `scripts/assemble.py` 的 `--upstream` 和 `--revision`。站点仍从本仓库的 `main` 分支 `docs/` 目录部署。
