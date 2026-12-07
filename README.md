# JLPT 日语语法库

语法主页和详情页由 `jlpt-grammar-notes` 的 `grammar_N1.json` 至 `grammar_N5.json` 生成。每条语法按源数据的键生成固定路径，例如 `N2_ageku` 对应 `n2/ageku/`。

使用 Python 3.8 或更新版本重新生成并预览：

```sh
python3 build.py ../jlpt-grammar-notes
python3 -m http.server 8000 --directory docs
```

打开 <http://localhost:8000/>。GitHub Pages 发布 `main` 分支的 `/docs`；更新源资料后，重新生成并提交 `docs/`。

在本项目中打开 Codex，输入 `$publish-jlpt-grammars 用最新语法资料更新并发布网站`，即可执行生成、检查和部署验证。[查看发布 skill](.agents/skills/publish-jlpt-grammars/SKILL.md)

首页社媒链接取自[日系生活家站点的配置](https://github.com/everjapan/everjapan.github.io/blob/main/_config.yml)。
