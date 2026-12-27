# custom/ — 栖的 IB 定制层

上游 IB 文件一字不动；全部定制以注入补丁形式收在这里，分支 `qi/custom`。

## 组件

- `apply-patch.py` — 服务器现行注入脚本（1213 行）：每次从上游原版复制
  `index.html` 生成对外 `site/`，注入 8 组补丁（云同步、图片编辑、像素字体、
  工具行 tc5、发文件 fs4、全局层、气泡实验室全局模式、SW 缓存）。
  上游更新后重跑即可。回滚：服务器上还原 `apply-patch.py.bak-*` 后重跑。
- `global-layer/` — 全局层 dmp 各版源（现行 v29：粉色层、气泡修复、油表
  仪表盘、像素字体开关）+ 构建/部署/补丁脚本（build_dmp_*、deploy_dmp_*、
  patch_*）。历史版本留底，之后靠 git 历史管版本。
- `adapter/adapter.js` — ib-adapter 现行版（1.5.1-tc5）：OpenAI 兼容接口接
  Codex app-server、工具行标记（只带工具名/状态/耗时，不带参数）、
  `/v1/stats` 油表数据端点。密钥走服务器 `.env`，不进仓库。
- `ib-sync/` — 云同步前后端（ib-sync.js + server.js，1.0.8）。
- `ib-imgedit/ib-imgedit.js` — 图片编辑器。
- `ib-cors/server.js` — CORS 中转（92 行）。
- `apk/` — IB Android 壳源码（只源码；签名 keystore 与 .apk 成品不进仓库）。
- `fonts/` — 缝合像素字体 12/10 分片（OFL-1.1，LICENSE 随附），自托管同域加载。

## 红线

- `.env`、keystore、`pass.txt`、数据备份永不进仓库（见 `.gitignore`）。
- 工具行只显示工具名/状态/耗时，永不带参数、命令原文、搜索词或结果。
- IB 系统提示词置空，不复制 anchor 进提示词；对话摘要开关保持关闭。
