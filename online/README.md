# 线上最新版前端构建产物

本目录保存 **C//CAT 线上最新版**（2026-12-23 抓取）的前端静态构建产物，用于归档与对照。

- 线上地址：<https://clearning-workbench.app.workbuddy.host/?sharecode=DDRGN2DF4Y>
- 抓取时间：2026-12-23
- 主入口：`index.html`（引用 `/assets/index-B14EFFaT.js`、`/assets/index-DKgAEQke.css`）
- 文件构成：17 个静态资源（HTML、JS 主包与 3 个懒加载分包、CSS、8 个字体、3 个品牌图片）

## 与仓库源码的关系

- 本目录仅为**编译后的前端产物**，不含 TypeScript/React 源码，也不含后端 Python 源码。
- 线上版本相对仓库 `main` 分支（commit `c0cb8c6`，2026-12-07 更新）包含更新的功能，例如大模型配置、多文件代码编辑、作答进度恢复、教材顺序练习等；这些新功能的源码尚未合入本仓库。
- 线上部署使用 FastAPI + SQLite 后端，前端通过相对路径调用 `/api/*`；单独打开本目录的 `index.html` 只能看到界面，无法登录或保存数据。

## 校验

各文件与线上服务返回内容逐字节一致（递归提取 HTML、JS、CSS 中的全部静态引用并下载，共 17 个文件）。
