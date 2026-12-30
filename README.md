# C Learning OS · C//CAT

> 面向大学生与 C 语言初学者的**游戏化智能学习工作台**：知识学习、条件出题、限时练习、服务端保密的模拟考试、闯关地图、AI 助手与代码运行，全部围绕真实作答记录运转。

[![License: MIT](https://img.shields.io/badge/License-MIT-58EB04.svg)](LICENSE)
[![React](https://img.shields.io/badge/React-19-149ECA.svg)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6.svg)](https://www.typescriptlang.org)

这不是一个静态展示页面，而是一套能真正跑起来的完整系统：12 章 / 75 个知识点、**1412 道题（互斥单库归属：LeetCode 164 / 专升本 811 / 本科 386 / 考研 51，另加 AI 实时题库）**、46 套试卷、专升本每日打卡、三类联网排行榜、级联删除、服务端判分、真实经验值与成就解锁。所有统计数字都来自你的作答记录，没有一条是写死的。

<!-- 截图：工作台 / 闯关地图 / 代码答题区 -->
![学习工作台](docs/screenshots/dashboard.png)
![代码逐行拆解](docs/screenshots/code-breakdown.png)
![闯关地图](docs/screenshots/map.png)
![代码答题区](docs/screenshots/code-practice.png)

---

## 在线体验

**https://c-learning-os.app.workbuddy.host/?sharecode=AYKQHKKFE5**

演示环境为随包 SQLite 版本（无需外部数据库），用 **学校 + 专业 + 学号 + 姓名 + 班级 + 密码** 注册，表单内容自动暂存在浏览器；登录只需 **姓名 + 学号 + 密码**。发布新题库时会**保留已注册账号**（只刷新题目与试卷），不会因为一次发布就把你的账号清掉。想长期使用请按下方「快速开始」本地部署。

在线体验环境预置演示账号：姓名 **`演示同学`**、学号 **`2024000001`**、密码 **`demo1234`**；随包 `seed.db` 出厂不含用户数据，仅线上库保留已注册账号与作答记录。

> 访问时请保留 `?sharecode=AYKQHKKFE5`，直接打开裸域名会提示「链接不完整」。

---

## 最近更新（2026-12-30）

- **代码运行引擎升级为 gcc 真实编译执行**：`/api/ai/run` 先用 `gcc -std=c11 -O2 -Wall` 编译，再以 stdin 真实运行（支持 `scanf`、`struct`、`switch`、前置 `++`、`%=`、`sizeof(int)` 等完整 C11 语法），带 5 秒超时、CPU/内存/输出限制与信号错误中文提示；当部署环境禁止执行二进制时自动回退到增强版受限解释器（同样支持 stdin/scanf）。每次运行使用独立临时目录，无共享状态。
- **作答页操作栏统一**：练习页与考试页右上角统一放置「提交所有答案」/「交卷」；右下角当前提交位置改为荧光绿色「下一题」，切换前自动保存当前答案；切换题目时清空上一题的运行输出与 stdin。
- **并发交卷原子占位**：练习与考试交卷增加条件更新原子占位，防止多端/双击重复提交导致重复加分与错题计数；多账号同时登录、并发编译运行已通过 5 账号 × 15 并发用例验证。
- **题库互斥单库归属（修复选库串题）**：每道题只归属一个题库，按真实来源标签划分（LeetCode 164 / 专升本 811 / 本科 386 / 考研 51）；组卷严格只从当前选择题库抽题，题量不足时自动补题、AI 出题与自编题均只归入当前题库，不再叠加其他题库标签。存量库可用 `python tools/reassign_single_bank.py path/to/seed.db` 幂等重分。
- **专升本 · 谭浩强第 5 版教材刷题专栏**：在专升本专栏新增「教材刷题（谭浩强第5版）」标签页，按《C程序设计教程（第5版）》第 1~10 章及拓展专题分类，支持按例题/作业、难度、题型、作答状态筛选，并可一键按章节或筛选集发起专升本限时刷题或模拟考试。
- **练习模式右侧 AI 助手与问答引擎升级**：在练习作答界面右侧嵌入专属 AI 代码助教（支持概念答疑、代码查错、当前题目快捷带入上下文）；**正式考试模式服务端与界面均不加载 AI 助手**；同时强化规则引擎与离线兜底解析质量。
- **作答进度实时追踪与状态筛选**：新增统一作答聚合服务（`attempt_service.py`），在专升本专栏（北京考区、教材刷题、历年试卷、习题翻找）实时展示已刷题数/已做套卷数、每道题 `未作答 / 已答对 · N次 / 曾答错 · N次` 与每套卷作答次数及正确率，支持按作答状态过滤未刷与错题。
- **专升本在线作答同步保存与个人档案联动**：专升本弹窗「在线作答」提交后持久化保存至练习记录、错题本、学时、经验与成就系统；个人中心 `/profile` 展示 8 项实时学习指标与「最近档案同步记录」（点击直达报告与 `/archive` 完整学习档案）。
- **多账号并发登录与后端同步加固**：本地与单端口 SQLite 统一开启 `WAL` 与 `busy_timeout=15000`，支持多浏览器 / 无痕窗口 / 多设备同时登录不同账号并行刷题、个人档案严格隔离、排行榜实时共享同步。

### 历史更新（2026-12-07）

- **知识课堂与教材一一对应**：以谭浩强《C程序设计教程（第5版）》核心大纲编排 **155 道教材同步题（77 道关键例题 + 78 道课后作业）**，全量覆盖 **12 章 / 75 个知识点**；合并为一个统一课堂入口，按「知识体系讲解 → 教材关键例题与逐行拆解 → 看完即练配套作业」闭环学习，并同步进入练习题库。
- **北京专升本题库扩充**：北京专升本题库扩充至 **153 题 / 22 套试卷**（含 18 套三校考纲模拟卷及 4 套往年真题汇编卷），覆盖北京联合大学、北京石油化工学院、北方工业大学高频考点，所有 C11 程序均经 `gcc` 校验。
- **排行榜纯真实排名**：移除所有虚拟演示榜单数据，直接按已注册校园账号的真实学习、练习与考试记录实时排名。

### 历史更新（2026-12-03）

- **专升本专栏上线**：位于「编程练习」下方，默认北京考区；专升本可用题 721 道，其中北京题 334 道（三校公开考纲 + 23 道官方参考样题），18 套北京考纲模拟卷 + 10 套外省卷。
- **注册 / 登录重构**：注册填学校、专业、学号、姓名、班级、密码并自动保存；登录只填姓名 + 学号 + 密码；新增个人中心。
- **日 / 夜双主题**：夜间深色为默认，日间白底；按 Astryx 令牌重校字阶与对比度，解决「字太小、看不清」。
- **联网排行榜**：最长练习时间、正确率最高、刷题最多三榜，全部由真实作答记录聚合。
- **题库总量**：1412 道题（互斥单库：LeetCode 164 / 专升本 811 / 本科 386 / 考研 51，另加 AI 实时题库）、46 套试卷；编程题参考答案全部为可编译 C 代码。
- **发布修复**：单端口发行版按种子指纹识别种子变更，新题库发布后即时生效；迁移时保留用户账号与学习数据，仅丢弃指向已删除题目的明细。
- **登录修复**：注册与登录对首尾空格（含全角空格）容错；错误提示区分「该学号未注册」「姓名与学号不匹配」「密码不正确」；注册成功后自动把姓名/学号写入登录草稿，退出再登录只需输密码。

完整提交历史：<https://github.com/Cicily17/C-Learning-OS/commits/main>

---

## 功能亮点

| 模块 | 能力 |
| --- | --- |
| 学习工作台 | 今日任务舱：当前章节目标、等级环、正确率 / 掌握率 / 练习数 / 待复习错题四项 HUD，下方是三条主线入口、学习路径、今日任务、最近考试与正确率趋势 |
| 知识课堂 | 12 章 / 75 个知识点，章节目录 + 关键字搜索，教学详情（核心概念、语法、常见错误、关联知识点），进度与收藏 |
| 代码逐行拆解 | 内置 C 静态分析器：逐行给出「在做什么 / 为什么这样写」，可点击代码行与讲解双向定位，附执行轨迹、真实输出推演、易错点与结构统计（不依赖大模型，代码不出浏览器） |
| 编程练习 | 五题库（LeetCode / 专升本 / 本科 / 考研 / AI，互斥单库归属）、知识点树形多选、四档难度、自定义题量、六档时限、九种题型；实时可用题量预览，题量不足时仅在当前题库内自动补题 |
| 专升本专栏 | 位于「编程练习」下方，含「北京考区」「教材刷题（谭浩强第5版）」「历年试卷」「习题翻找」「专项练习 / 考试」五栏：实时展示每道题 / 每套卷作答记录与状态筛选；北京按三校公开考纲编排并含往年真题汇编卷；弹窗「在线作答」交卷即同步保存至个人学习档案与错题本；内置每日打卡 |
| 联网排行榜 | 从真实学习 / 练习 / 考试记录实时聚合：最长练习时间、正确率最高（至少 5 题）、刷题最多三榜，显示自己在榜上的位置 |
| 个人中心 & 学习档案 | 查看学校、专业、学号、姓名、班级与 8 项实时同步指标（等级、经验、连续天数、学时、练习数、模拟考数、平均正确率、待复习错题），最近同步记录直达详情报告；完整档案支持记录级联删除与实时重算 |
| 日 / 夜模式 | Astryx 主题令牌统一驱动字体与配色，夜间深色为默认、日间白色背景；侧栏顶部可随时切换，字号与对比度按主题分别校准 |
| 代码答题区 | 左题目 / 右代码（练习模式额外提供右侧栏专属 AI 代码助教，考试模式不提供）：题目信息、测试方法提取、AI 思路提示；内联幽灵补全（输入前 2 个字母即联想，可 ↑↓ 挑选、Tab 接受）；底部运行区支持 stdin 与 gcc 语法检查 |
| 模拟考试 | 按章节 / 知识点 / 题型 / 分值组卷，倒计时自动交卷，答题卡与疑难标记，服务端判分，考试报告（分数构成、薄弱项、建议、导出） |
| 答案订正 | 练习与考试报告均支持**逐题对照**：题号导航（对绿错红）、只看错题、你的答案 / 正确答案 / 解析 / 得分，←→ 键翻题；编程题的参考答案以 **可复制的 C 代码块** 呈现 |
| 闯关地图 | 4×3 蛇形 12 节点赛博朋克地图，四种关卡状态，经验值与等级、6 枚成就、3 项每日任务；解锁只看上一章挑战结果 |
| AI 助手 | 概念解释、代码分析、编译错误解读、错题复盘、复习建议；**考试进行中服务端直接拒绝辅助请求** |
| 学习档案 | 练习 / 考试历史、错题本、收藏；**删除单条或清空后，正确率面板、趋势与错题统计立即按剩余记录重算** |

### 几条不打折的业务规则

- **考试保密做在服务端**：答案存于独立表 `exam_answer_keys`；考试进行中的接口走字段白名单，不下发答案、解析、分值或分数；交卷前访问报告返回 403，重复交卷返回 400。
- **奖励不可伪造**：EXP 只由答对数、知识点掌握、挑战通过和考试成绩产生，没有前端加分入口。
- **删除是真删除**：级联清理作答明细与学习记录，并回退错题本计数，统计不会残留幽灵数据。
- **密钥不落前端**：AI Key 只存在服务端配置，配置接口不回传密钥。
- **不虚构数据**：条件不满足时返回 409 并提示放宽条件，没有记录就展示空状态。
- **题目标注来源**：北京专升本没有全市统一真题，18 套卷面明确标注「考纲模拟卷」；23 道公开官方参考样题单独标记来源。单选 / 填空题经过第二次独立作答复核，答案不一致或答案不唯一的题目直接下架，宁缺毋滥。

---

## 技术栈

- **前端**：React 19 + TypeScript + Vite 6 + Tailwind CSS 3 + [Astryx](https://www.npmjs.com/package/@astryxdesign/core) 组件库（`c-cyber` 主题）+ ECharts + Prism + Lucide
- **后端**：Python 3.10+ / FastAPI + SQLAlchemy 1.4 + PostgreSQL（生产）或 SQLite（单端口发行版）+ PyJWT + bcrypt
- **AI**：兼容 OpenAI Chat Completions 协议（默认对接 DeepSeek）；未配置密钥时自动回退内置规则引擎，功能不中断
- **视觉**：Cyberpunk / Dark Tech + 日 / 夜双主题；夜间默认，日间白底。语义化设计 token 分色（荧光绿主操作、电光蓝学习、科技紫 AI、活力橙挑战、警示红错误），字阶与对比度按 Astryx 令牌统一校准，配色集中在 `frontend/src/styles/index.css` 与 `frontend/tailwind.config.js`，主题切换在 `frontend/src/theme.tsx`

---

## 快速开始

### 前置条件

Python 3.10+、Node.js 18+、PostgreSQL 13+（也可直接用下方的 SQLite 单端口版本）；gcc 可选，仅用于代码的 C11 语法检查。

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

适合丢到一台小服务器上给别人用，不需要 PostgreSQL，也不需要两个端口：

```bash
npm --prefix frontend run build              # 先构建前端
python tools/build_single_port.py            # 打包到 build/single-port

cd build/single-port
pip install -r requirements.txt
PORT=8000 python main.py                     # API + 前端同端口
```

打包脚本会把后端代码、前端产物、`seed.db`（章节 / 知识点 / 题库 / 试卷，**不含任何用户数据**）和单端口入口组装到一起；首次启动自动把 `seed.db` 复制成 `data/app.db`，之后的数据都写在这个文件里；`single_port/main.py` 在 `seed.db` 更新重启时会自动保留已有注册用户账号与历史作答记录，并开启 SQLite `WAL` 模式支持多账号同时访问。

> 如果在 **WorkBuddy** 上更新已发布网址（如 `c-learning-os.app.workbuddy.host`），需在**原先绑定该应用（`applications.yaml` 中同一 `locator`）的工作区**重新发布覆盖 `build/single-port`；在全新空白目录发布会生成另一个独立站点地址，不会更新原分享链接。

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
│   │   ├── ai/               # 规则引擎、LLM provider、C 子集解释器
│   │   ├── models.py         # 24 张数据表（含学生身份字段与专升本打卡）
│   │   ├── schemas.py        # 接口契约（含考试字段白名单、考区/院校筛选）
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
├── tools/build_single_port.py
└── docs/                     # 运行说明、测试报告、已知问题、截图
```

主要数据表：`users`（学校 / 专业 / 学号 / 姓名 / 班级）、`chapters`、`knowledge_points`、`questions`、`question_options`、`practice_sessions`、`practice_answers`、`exam_papers`、`exam_questions`、`exam_answer_keys`、`exam_sessions`、`exam_answers`、`learning_records`、`wrong_questions`、`favorites`、`achievements`、`user_progress`、`zsb_checkins`。

---

## API 概览

| 前缀 | 说明 |
| --- | --- |
| `/api/auth` | 注册、登录、当前用户 |
| `/api/learning` | 章节、知识点、学习进度、收藏、工作台统计 |
| `/api/practice` | 组卷、答题、提交判分、历史删除、错题、分层提示 |
| `/api/exams` | 组卷、考试过程、交卷判分、考试报告 |
| `/api/game` | 关卡地图、等级、成就、每日任务、章节挑战 |
| `/api/zsb` | 专升本总览、北京考区院校 / 试卷 / 题目筛选、每日打卡、试卷练习 |
| `/api/leaderboard` | 三类实时榜单：最长练习时间、正确率最高、刷题最多 |
| `/api/ai` | 助手对话、代码提示、C 代码运行、配置状态 |
| `/api/questions` | 可用量预览、AI 出题、自编题、我的题目 |

完整接口文档：启动后端后访问 `http://127.0.0.1:8000/docs`。

> 鉴权同时支持 `Authorization: Bearer <token>` 与 `X-Auth-Token: <token>`。后者用于网关会改写 `Authorization` 头的反向代理场景。

---

## 已知限制

- 代码运行使用**受限 C 子集解释器**（变量、数组、指针、递归、循环、`printf`、`strlen`、`sizeof`），不支持结构体与文件 IO；线上运行请放在容器里做资源隔离。
- 考试题目只来自固定题库，AI 实时出题不进入正式考试，以保证公平与可复核。
- `streak_days` 目前按练习提交累加，尚未按自然日零点刷新。
- AI 题库实时组卷依赖外部大模型，未配置密钥时会回退到本地题库。
- 北京专升本专业课由考点校自主命题，没有全市统一真题；本项目按三校公开考纲与 23 道官方参考样题编排，18 套卷明确标注「考纲模拟卷」，不冒充原卷。外省 10 套卷为公开资料整理与改编，使用前请对照报考院校当年大纲。
- 公网演示版使用随包 SQLite：发布新题库时会保留账号与学习数据，但仍建议按「快速开始」本地部署或接 PostgreSQL 做长期存储。

---

## 参与贡献

Issue 与 PR 都欢迎。提交前请至少跑一遍 `backend/tests/` 与 `npm --prefix frontend run build`。

## License

[MIT](LICENSE) © 2026 Cicily
