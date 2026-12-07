# Gooboo 中文 Wiki v1.6.3

v1.6.3 直接扩展 [starysnow 的 VitePress 工程](https://github.com/starysnow/GoobooWiki)。保留原首页卡片、顶栏、侧栏、FAQ、查询表和计算器。进入玩法即可查看对应的新规则；不必在两个独立网站间对照。1.5.8 与 1.6.0 的 Git 分支不需改动。

## 在本机查看

需要 Python 3.8+、Git、Node.js 20+、npm。命令在包含本文件的目录运行。默认生成目录不能预先存在，防止覆盖已有资料。首次构建需能访问 GitHub 与 npm。100 个原始数据路由的公式由随包的原版 MathJax 在浏览时排版，避免一次构建展开所有表格的 SVG；其它文章仍由原插件预排。

```sh
bash build-wiki.sh --with-archives --site http://localhost:8000/wiki/ --output preview/wiki
python3 -m http.server --directory preview 8000
```

打开 <http://localhost:8000/wiki/>。导航栏的「wiki版本」同时列出三版，站内「切换 Wiki 版本」（`pages/versions/`）列出上游源码和完整历史版本 ZIP。两个档案站分别编译自固定历史提交，而非把最新数据套上不同版本号。旧站只调整部署路径、跨版本入口和原始数据表的公式排版时机，不补写或回改当年的条目；当年原本没填写的内容也不会伪装成已有。版本之间切换会到相应首页。

默认不带 `--with-archives`，只构建 1.6.3；1.6.0 链至作者公开原站，1.5.8 链至历史入口（含作者原站、固定分支及下载；原旧站可能要求登录）。两种模式都只在本机生成文件，不会上传 GitHub 或启用 Pages。如要公开再分发历史网页、插图及第三方社区文字，请先核实其授权；本扩展不重新授权原资料。

## 改动位置与核查

- `prepare-wiki.py` 在全新原始工作副本上生成实际的 VitePress Markdown、Vue 导航和 JSON 表。不会创建 iframe，也不会把原界面重新仿制一遍。想编辑结果：检出下方的 1.6.0 提交，执行 `python3 prepare-wiki.py 原始工作副本 --site http://localhost:5173/`。排除签入仓库的旧 node_modules，使用 `npm ci --ignore-scripts`；执行 `node toolscript/build-data-index.js` 后即可用 `npm run docs:dev`（或 `npx vitepress dev`）预览。
- `wiki-1.6.3.json` 保存独立撰写的中文条目及原数据表的增量：18 张 JSON 表共 49 个单元格。每个修改记录都有原值指纹；源码换版会终止，而不是静默改错行。12 张表按原 Wiki 转表流程，对同一组 1.6.0 / 1.6.3 游戏模块比对；另 6 张职业表按官方勇气参数变更核对。声望宝藏上限常量换成实际显示值 2。
- 六个已有玩法页增补新版实用说明；填入原首页中原先没有实际主题页的入口。部落可展开装备与六种受影响职业表，宝藏、学校、卡片等可直接查原数据。来源和公式链接置于对应文章。
- 原表大多用内部名称或程序表达式，有些旧字段本来就未解析。1.6.3 没有重写原游戏引擎、Excel 数据源、翻译器，也不声称所有旧 FAQ 已逐字重审。发生差异时先看新版条目及其明确固定的游戏源码。
- 游戏：[v1.6.0 → v1.6.3 变更](https://github.com/Tendsty/gooboo/compare/v1.6.0...v1.6.3)，[固定的 v1.6.3 源码](https://github.com/Tendsty/gooboo/tree/b775d125d5b67e845a32ed05df56694b085892aa)。旧 Wiki：[v1.6.0 基座](https://github.com/starysnow/GoobooWiki/tree/8328a067805b6ddcd42fb29c9747b18d7de6730c)、[v1.5.8 档案](https://github.com/starysnow/GoobooWiki/tree/30b132281dacc90a044bce68389205eced33349a)。

生成结果为标准静态目录，可在获得对应内容的公开托管授权后使用普通静态服务器。项目子路径由 `--site` 控制，不要求绑定自定义域名。构建脚本不会读取账号、token，也不会更改仓库分支。
