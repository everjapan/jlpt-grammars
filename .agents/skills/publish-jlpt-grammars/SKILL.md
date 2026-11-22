---
name: publish-jlpt-grammars
description: Rebuild and publish the JLPT grammar website on GitHub Pages after grammar_N?.json files change in jlpt-grammar-notes. Use for syncing, previewing, or releasing updated grammar content in the jlpt-grammars repository.
---

# 更新 JLPT 日语语法库

在 `jlpt-grammars` 仓库根目录运行。源资料默认在 `../jlpt-grammar-notes`。GitHub Pages 从 `everjapan/jlpt-grammars` 的 `main:/docs` 发布，公开地址为 <https://everjapan.com/jlpt-grammars/>。

1. 用 `git status --short` 检查站点仓库，并确认源目录中的 `grammar_N?.json` 是本次要发布的版本。构建读取源目录当前文件，未提交的源资料编辑也会进入输出。用户指定源路径时沿用该路径。
2. 运行 `python3 build.py ../jlpt-grammar-notes`。脚本会重建整个 `docs/`，因此先保留其中任何与本次更新无关的工作。修复构建错误后再继续。同一源 `key` 对应同一网址，例如 `N2_ageku` 对应 `n2/ageku/`。
3. 查看 `git status --short -- docs`、`git diff --stat -- docs` 和 `git diff --check -- docs`。核对首页的分组数量、站点地图中的网址，以及新增或修改的代表性详情页。若整组页面意外消失或既有网址被删除，先与源文件核对。需要预览时，运行 `python3 -m http.server 8000 --directory docs`。如果生成结果没有变化，报告无需发布。
4. 用户要求发布时，仅暂存本次生成的 `docs/` 变更，检查暂存差异，提交并沿仓库的正常流程推送到 `main`。仅要求预览时，完成本地检查即可。
5. 用 `gh run list --branch main --commit <提交哈希>` 找到这次提交的 Pages 部署，用 `gh run watch <运行ID> --exit-status` 确认成功。部署成功后，访问线上首页和代表性变更页，核对实际内容。向用户报告语法条数、主要改动、提交和线上网址。部署失败时报告失败环节与实际线上状态。
