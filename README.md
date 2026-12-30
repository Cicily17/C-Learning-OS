# C Learning OS · C//CAT

> 面向大学生与 C 语言初学者的**游戏化智能学习工作台**：知识学习、条件出题、限时练习、服务端保密的模拟考试、专升本冲刺专栏、闯关地图、AI 助手与真实 C 代码运行，全部围绕真实作答记录运转。

[![License: MIT](https://img.shields.io/badge/License-MIT-58EB04.svg)](LICENSE)
[![React](https://img.shields.io/badge/React-19-149ECA.svg)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6.svg)](https://www.typescriptlang.org)

这不是静态展示页，而是一套完整可运行的学习系统：**12 章 / 75 个知识点、1412 道题入库（1342 道启用）、46 套试卷**，覆盖知识课堂、教材同步刷题、互斥单库条件练习、专升本北京考区与历年卷、每日打卡、三类联网排行榜、服务端判分、经验值与成就解锁。所有统计数字都来自真实作答记录，没有一条是写死的。

## 数据规模

| 项目 | 数量 |
| --- | --- |
| 知识体系 | 12 章 / 75 个知识点 |
| 题库总量 | 1412 道（启用 1342 道，按互斥单库归属） |
| 启用题库分布 | LeetCode 164 / 专升本 741 / 本科 386 / 考研 51（另加 AI 实时题库） |
| 试卷 | 46 套 |
| 教材同步 | 谭浩强《C程序设计教程（第5版）》155 道例题与课后作业 |
| 北京专升本 | 464 道题 / 22 套卷（三校公开考纲 + 官方参考样题 + 往年真题汇编） |

![学习工作台](docs/screenshots/dashboard.png)
![代码逐行拆解](docs/screenshots/code-breakdown.png)
![闯关地图](docs/screenshots/map.png)
![代码答题区](docs/screenshots/code-practice.png)

---

## 在线体验

**新链接（主推）：https://c-learning-os-01670.app.workbuddy.host/?sharecode=JPMVBZNF5E**

**原链接（仍可用，保留历史账号与作答记录）：https://c-learning-os.app.workbuddy.host/?sharecode=AYKQHKKFE5**

- 两个链接均已同步到最新代码与全量题库；访问时**必须保留 `?sharecode=...`**，裸域名会提示「链接不完整」。
- 用 **学校 + 专业 + 学号 + 姓名 + 班级 + 密码** 注册，表单内容自动暂存在浏览器；登录只需 **姓名 + 学号 + 密码**。
- 原链接预置演示账号：姓名 **`演示同学`**、学号 **`2024000001`**、密码 **`demo1234`**；新链接为独立环境，**无预置演示账号**，需自行注册。
- 发布新题库时会**保留已注册账号与历史作答**（只刷新公共题库与试卷），不会因一次更新清空账号。
- 入口页已设置 `Cache-Control: no-store` 与构建版本参数，重新发布后不会再加载到旧版前端；若浏览器仍显示旧界面，请 `Ctrl + F5` 强制刷新一次。

---

## 功能亮点

| 模块 | 能力 |
| --- | --- |
| 学习工作台 | 今日任务舱：当前章节目标、等级环、正确率 / 掌握率 / 练习数 / 待复习错题四项 HUD，下方是三条主线入口、学习路径、今日任务、最近考试与正确率趋势 |
| 知识课堂 | 12 章 / 75 个知识点，章节目录 + 关键字搜索，教学详情（核心概念、语法、常见错误、关联知识点），配套教材例题与课后作业、进度与收藏 |
| 代码逐行拆解 | 内置 C 静态分析器：逐行给出「在做什么 / 为什么这样写」，代码行与讲解双向定位，附执行轨迹、真实输出推演、易错点与结构统计（不依赖大模型，代码不出浏览器） |
| 编程练习 | 五题库（LeetCode / 专升本 / 本科 / 考研 / AI，互斥单库归属）、知识点树形多选、四档难度、自定义题量、六档时限、九种题型；实时可用题量预览，题量不足时仅在当前题库内自动补题，绝不串库 |
| 专升本专栏 | 「北京考区」「教材刷题（谭浩强第5版）」「历年试卷」「习题翻找」「专项练习 / 考试」五栏；实时展示每道题 / 每套卷作答状态并支持筛选；弹窗「在线作答」交卷即同步保存至个人学习档案与错题本；内置每日任务打卡 |
| 联网排行榜 | 从真实学习 / 练习 / 考试记录实时聚合：最长练习时间、正确率最高（至少 5 题）、刷题最多三榜，显示自己在榜上的位置 |
| 个人中心 & 学习档案 | 查看学校、专业、学号、姓名、班级与 8 项实时指标（等级、经验、连续天数、学时、练习数、模拟考数、平均正确率、待复习错题），最近同步记录直达详情报告；完整档案支持记录级联删除与实时重算 |
| 日 / 夜模式 | Astryx 主题令牌统一驱动字体与配色，夜间深色为默认、日间白底；侧栏顶部随时切换，字号与对比度按主题分别校准 |
| 代码答题区 | 左题目 / 右代码（练习模式额外提供右侧栏专属 AI 代码助教，考试模式不提供）：题目信息、测试方法提取、AI 思路提示；内联幽灵补全（输入前 2 个字母即联想，↑↓ 挑选、Tab 接受）；底部运行区支持 stdin 与 gcc 真实编译执行 |
| 作答操作栏 | 练习页与考试页右上角统一「提交所有答案」/「交卷」；右下角当前提交位置统一为荧光绿「下一题」，点击先自动保存当前答案再跳题，切换题目时清空上一题运行输出与 stdin |
| 模拟考试 | 按章节 / 知识点 / 题型 / 分值组卷，倒计时自动交卷，答题卡与疑难标记，服务端判分，考试报告（分数构成、薄弱项、建议、导出） |
| 答案订正 | 练习与考试报告均支持**逐题对照**：题号导航（对绿错红）、只看错题、你的答案 / 正确答案 / 解析 / 得分，←→ 键翻题；编程题参考答案以 **可复制的 C 代码块** 呈现 |
| 闯关地图 | 4×3 蛇形 12 节点赛博朋克地图，四种关卡状态，经验值与等级、6 枚成就、3 项每日任务；解锁只看上一章挑战结果 |
| AI 助手 | 概念解释、代码分析、编译错误解读、错题复盘、复习建议；**考试进行中服务端直接拒绝辅助请求** |

### 几条不打折的业务规则

- **考试保密做在服务端**：答案存于独立表 `exam_answer_keys`；考试进行中的接口走字段白名单，不下发答案、解析、分值或分数；交卷前访问报告返回 403，重复交卷返回 400。
- **奖励不可伪造**：EXP 只由答对数、知识点掌握、挑战通过和考试成绩产生，没有前端加分入口。
- **删除是真删除**：级联清理作答明细与学习记录，并回退错题本计数，统计不会残留幽灵数据。
- **密钥不落前端**：AI Key 只存在服务端配置，配置接口不回传密钥。
- **不虚构数据**：条件不满足时返回 409 并提示放宽条件，没有记录就展示空状态。
- **题目标注来源**：北京专升本没有全市统一真题，考纲卷明确标注「考纲模拟卷」；官方参考样题单独标记来源。单选 / 填空题经过第二次独立作答复核，答案不一致或答案不唯一的题目直接下架，宁缺毋滥。

---

## 技术栈

- **前端**：React 19 + TypeScript + Vite 6 + Tailwind CSS 3 + [Astryx](https://www.npmjs.com/package/@astryxdesign/core) 组件库（`c-cyber` 主题）+ ECharts + Prism + Lucide
- **后端**：Python 3.10+ / FastAPI + SQLAlchemy 1.4 + PostgreSQL（生产）或 SQLite（单端口发行版）+ PyJWT + bcrypt
- **代码运行**：`gcc -std=c11 -O2 -Wall` 真实编译执行 + 受限 C 子集解释器兜底
- **AI**：兼容 OpenAI Chat Completions 协议（默认对接 DeepSeek）；未配置密钥时自动回退内置规则引擎，功能不中断
- **视觉**：Cyberpunk / Dark Tech + 日 / 夜双主题；夜间默认，日间白底。语义化设计 token 分色（荧光绿主操作、电光蓝学习、科技紫 AI、活力橙挑战、警示红错误），配色集中在 `frontend/src/styles/index.css` 与 `frontend/tailwind.config.js`，主题切换在 `frontend/src/theme.tsx`

---

## 快速开始

### 前置条件

Python 3.10+、Node.js 18+、PostgreSQL 13+（也可直接用下方的 SQLite 单端口版本）；**建议安装 gcc**（用于 C 代码的真实编译与运行，未安装时回退到内置解释器，但不支持结构体等完整 C11 特性）。

### 1. 后端

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env      # 改 DATABASE_URL / SECRET_KEY
createdb clearning

python -m app.seed              # 12 章 / 75 知识点 / 基础题库
python -m app.seed_expansion    # 扩充至 9 题型 × 4 难度
python -m app.migrate_banks     # 打题库标签（幂等）
python -m app.seed_leetcode 160 # 抓 LeetCode 中文真题（需联网）
python -m app.seed_bank_ai 本科 12   # 用大模型按考纲生成（需配置密钥）
python tools/reassign_single_bank.py path/to/app.db  # 将存量题库重分为互斥单库（幂等）

uvicorn app.main:app --host 127.0.0.1 --port 8000   # 文档：/docs
```

`.env` 关键项：

```dotenv
DATABASE_URL=postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/clearning
SECRET_KEY=请替换为强随机字符串
CORS_ORIGINS=http://127.0.0.1:5174

# 可选：不填则用内置规则引擎
AI_PROVIDER=deepseek
AI_API_KEY=你的密钥
AI_MODEL=deepseek-chat
AI_BASE_URL=https://api.deepseek.com
```

### 2. 前端

```bash
cd frontend
npm install
npm run dev        # http://127.0.0.1:5174，/api 已代理到 8000
```

打开 `/login` 注册账号即可，无需预置用户。

---

## 单端口发行版（一个进程 + 一个 SQLite 文件）

适合部署到一台小服务器上给别人使用，不需要 PostgreSQL，也不需要两个端口：

```bash
npm --prefix frontend run build              # 先构建前端
python tools/build_single_port.py            # 打包到 build/single-port

cd build/single-port
pip install -r requirements.txt
PORT=8000 python main.py                     # API + 前端同端口
```

`single_port/main.py` 的关键行为：

- 首次启动把 `seed.db`（章节 / 知识点 / 题库 / 试卷，**不含任何用户数据**）复制成 `data/app.db`，之后所有数据写入该文件；
- 检测到 `seed.db` 指纹变化时，自动重建公共内容并**保留已有注册用户账号与历史作答记录**，仅丢弃指向已删除题目的明细；
- 开启 SQLite `WAL` + `busy_timeout=15000`，JWT 无状态鉴权，所有请求独立数据库会话，支持多账号同时登录、并发刷题与并发代码运行；
- HTML 入口返回 `Cache-Control: no-store` 并按构建产物时间戳给静态资源追加 `?v=`，避免重新发布后浏览器加载到旧版前端。

> 在 **WorkBuddy** 上更新已发布网址时，需在**原先绑定该应用（`applications.yaml` 中同一 `locator`）的工作区**重新发布覆盖对应发行目录；在全新空白目录发布会生成另一个独立站点地址，不会更新原分享链接。

---

## 测试

```bash
cd backend
PYTHONPATH=. python tests/test_flow.py      # 注册/学习/练习/判分/历史，21 项
PYTHONPATH=. python tests/test_phase2.py    # 考试保密、游戏化、AI、代码执行，42 项
PYTHONPATH=. python tests/test_phase3.py    # 题库扩充、AI 出题、自编题、删除历史，22 项
PYTHONPATH=. python tests/test_banks.py     # 五题库、按库组卷、AI 题库实时生成，21 项
```

四套端到端业务流共 **106 项断言**，使用随机用户名注册，不会污染正式数据。

---

## 目录结构

```
C-Learning-OS/
├── backend/
│   ├── app/
│   │   ├── routers/          # auth / learning / practice / exams / game / ai / questions / zsb / leaderboard
│   │   ├── ai/               # 规则引擎、LLM provider、gcc 执行器、C 子集解释器
│   │   ├── models.py         # 24 张数据表（含学生身份字段与专升本打卡）
│   │   ├── schemas.py        # 接口契约（含考试字段白名单、考区/院校筛选）
│   │   ├── question_banks.py # 互斥单库归属规则与可用题量统计
│   │   ├── question_generator.py # 条件组卷、库内自动补题、AI 出题持久化
│   │   ├── game_service.py   # 经验等级、成就、每日任务、章节解锁
│   │   ├── attempt_service.py# 练习与已交卷考试的逐题/逐卷作答状态聚合
│   │   ├── history_service.py# 删除记录时回退错题计数
│   │   ├── migrate_identity.py # 旧库补学校/专业/学号/姓名/班级字段
│   │   ├── qa_zsb_bank.py    # 专升本题库二次质检（独立作答复核）
│   │   └── seed*.py          # 分阶段种子数据、北京题库与模拟卷生成
│   └── tests/                # 端到端业务流测试
├── frontend/
│   └── src/
│       ├── pages/            # 工作台 / 知识 / 练习 / 考试 / 专升本 / 排行榜 / 个人中心 / 地图 / AI / 档案
│       ├── components/       # 布局、代码答题区、练习AI助教侧栏、教材卡片、逐行拆解、逐题订正、品牌组件
│       ├── lib/              # C 关键字补全、光标测量、C 表达式求值、逐行分析
│       ├── themes/           # Astryx 主题（c-cyber）
│       └── api/              # HTTP 客户端
├── single_port/              # 单端口入口与依赖清单
├── tools/
│   ├── build_single_port.py  # 单端口发行包组装
│   └── reassign_single_bank.py # 存量题库互斥单库重分（幂等）
└── docs/                     # 运行说明、测试报告、已知问题、截图
```

主要数据表：`users`（学校 / 专业 / 学号 / 姓名 / 班级）、`chapters`、`knowledge_points`、`questions`、`question_options`、`practice_sessions`、`practice_answers`、`exam_papers`、`exam_questions`、`exam_answer_keys`、`exam_sessions`、`exam_answers`、`learning_records`、`wrong_questions`、`favorites`、`achievements`、`user_progress`、`user_daily_tasks`、`zsb_checkins`。

---

## API 概览

| 前缀 | 说明 |
| --- | --- |
| `/api/auth` | 注册、登录、当前用户 |
| `/api/learning` | 章节、知识点、学习进度、收藏、工作台统计 |
| `/api/practice` | 组卷、答题、提交判分、历史删除、错题、分层提示 |
| `/api/exams` | 组卷、考试过程、交卷判分、考试报告 |
| `/api/game` | 关卡地图、等级、成就、每日任务、章节挑战 |
| `/api/zsb` | 专升本总览、北京考区院校 / 试卷 / 题目筛选、教材刷题、每日打卡、试卷练习 |
| `/api/leaderboard` | 三类实时榜单：最长练习时间、正确率最高、刷题最多 |
| `/api/ai` | 助手对话、代码提示、C 代码运行、配置状态 |
| `/api/questions` | 可用量预览、AI 出题、自编题、我的题目 |

完整接口文档：启动后端后访问 `http://127.0.0.1:8000/docs`。

> 鉴权同时支持 `Authorization: Bearer <token>` 与 `X-Auth-Token: <token>`。后者用于网关会改写 `Authorization` 头的反向代理场景（公网演示环境需使用 `X-Auth-Token` 直连 API）。

---

## 已知限制

- **代码运行安全**：`/api/ai/run` 优先使用 `gcc -std=c11 -O2 -Wall` 真实编译与运行（支持 stdin/scanf、结构体、文件 IO 等完整 C11；5 秒运行超时、12 秒编译超时，Linux 下以 `RLIMIT_CPU/AS/FSIZE` 限制资源，静态拦截危险调用）。若部署环境禁止执行编译产物，自动回退到内置受限解释器（不支持结构体与文件 IO）。**面向不可信用户的生产环境请放在容器 / 沙箱中运行**。
- 考试题目只来自固定题库，AI 实时出题不进入正式考试，以保证公平与可复核。
- `streak_days` 目前按练习提交累加，尚未按自然日零点刷新。
- AI 题库实时组卷依赖外部大模型，未配置密钥时会回退到本地题库。
- 北京专升本专业课由考点校自主命题，没有全市统一真题；本项目按三校公开考纲与官方参考样题编排，考纲卷明确标注「考纲模拟卷」，不冒充原卷。外省卷为公开资料整理与改编，使用前请对照报考院校当年大纲。
- 公网演示版使用随包 SQLite：发布新题库时会保留账号与学习数据，但仍建议按「快速开始」本地部署或接 PostgreSQL 做长期存储。

---

## 参与贡献

Issue 与 PR 都欢迎。提交前请至少跑一遍 `backend/tests/` 与 `npm --prefix frontend run build`。

## License

[MIT](LICENSE) © 2026 Cicily
