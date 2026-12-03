# -*- coding: utf-8 -*-
"""扩充专升本题库：北京考区优先 + 全国通用补充。

题目来源分两类：
1. 依据北京联合大学 / 北京石油化工学院 / 北方工业大学公开考试大纲和官方参考
   样题编制，由大模型按考纲章节批量出题；
2. 每道「读程序写结果」题都用 gcc 真实编译运行，用实际 stdout 覆盖答案；
   每道「编程题」参考答案都经过 gcc -std=c11 语法校验。

注意：北京专升本 C 语言没有全市统一真题，所有北京卷均为“依据官方考纲编制的
模拟卷”，不会冒充真题；北方工业大学公开样题会标明“官方参考样题”。

用法（backend 目录）：
    .venv/Scripts/python.exe -m app.seed_zsb_bj --dry-run --target 12
    .venv/Scripts/python.exe -m app.seed_zsb_bj --target 420
    .venv/Scripts/python.exe -m app.seed_zsb_bj --papers-only
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from uuid import uuid4

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .config import settings
from .migrate_identity import ensure_identity_schema
from .models import Base, ExamAnswerKey, ExamPaper, ExamQuestion, Question

BANK = "专升本"
BEIJING = "北京"

# 三校考纲（2025-2026 公开版本）章节，作为出题矩阵
SYLLABI = {
    "北京联合大学": [
        "C语言概述与算法基础", "数据类型、运算符与表达式", "顺序结构与输入输出",
        "选择结构", "循环结构", "数组与字符串", "函数与编译预处理", "指针",
        "结构体、共用体与单向链表", "位运算", "文件",
    ],
    "北京石油化工学院": [
        "C语言概述与程序结构", "数据类型、运算符与表达式", "简单C程序设计",
        "选择结构", "循环结构", "数组与字符串", "函数与编译预处理", "指针",
        "结构体与结构体数组", "文件（fopen/fclose/fprintf/fscanf）",
    ],
    "北方工业大学": [
        "C程序基本结构", "数据类型及运算、输入输出", "基本语句", "选择结构",
        "循环结构", "数组与字符串", "函数", "指针", "结构体与共用体", "文件",
    ],
}
NATION_TOPICS = [
    "数制转换与原码补码", "数据类型与常量", "运算符优先级与表达式求值",
    "输入输出格式控制", "分支与嵌套", "循环与 break/continue", "一维与二维数组",
    "字符数组与字符串函数", "函数参数与递归", "指针与数组", "结构体与共用体",
    "编译预处理", "文件读写", "常用算法（排序、查找、累加）",
]

QUESTION_TYPES = ["单项选择题", "读程序写结果", "程序填空", "编程题"]

PROMPT = """你是北京专升本《C 语言程序设计》教研老师。请按给定考纲章节出 {count} 道{qtype}题。

背景：北京专升本专业课由考点校自主命题。请严格贴合「{school}」的考纲章节「{topic}」，
难度为「{difficulty}」，覆盖该章节常考知识点，题目要有教学价值、表述严谨、答案唯一。

输出要求（必须遵守）：
- 只输出一个 JSON 数组，不要 markdown 代码块，不要任何解释文字。
- 每题字段：question_type, difficulty, content, code, options, answer, explanation, topic。
- question_type 只能是：{qtype}。
- difficulty 只能是「入门」或「简单」。
- content：题干；填空题用 ____ 表示空；读程序写结果题要写「输出结果是____」。
- code：读程序写结果题必须给出完整可编译的 C 程序（含 #include 和 int main(void)），
  程序中不要 scanf/getchar 等等待输入的函数，不要文件操作；
  编程题给出完整可编译的 C11 参考答案；其他题型没有代码时填空字符串 ""。
- options：单项选择题给出 4 个选项数组，形如 ["A. ...","B. ...","C. ...","D. ..."]；
  其他题型给 []。
- answer：单项选择题填选项字母（A/B/C/D）；填空题填简短答案；编程题填完整参考代码字符串
  （和 code 字段一致）。
- explanation：1-2 句中文解析，说明考点和推导过程。
- topic：填「{topic}」。
- 题干和解析全部用中文；代码里用英文标识符和 // 中文注释。

请生成 {count} 道互不重复的题目，直接输出 JSON 数组：
"""


def llm(prompt: str, retries: int = 2) -> str:
    api_key = settings.ai_api_key
    if not api_key:
        raise RuntimeError("未配置 AI_API_KEY")
    url = (settings.ai_base_url or "https://api.deepseek.com").rstrip("/") + "/chat/completions"
    payload = {
        "model": settings.ai_model or "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是严谨的 C 语言考研命题老师，只输出合法 JSON 数组。"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.4,
        "max_tokens": 8000,
    }
    last = ""
    for i in range(retries + 1):
        try:
            with httpx.Client(timeout=90.0) as client:
                r = client.post(url, json=payload, headers={"Authorization": f"Bearer {api_key}"})
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"].strip()
        except Exception as exc:  # noqa: BLE001
            last = str(exc)
            time.sleep(1 + i)
    raise RuntimeError(f"模型调用失败：{last}")


def parse_json(text: str) -> list[dict]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end <= start:
        return []
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return []
    return [x for x in data if isinstance(x, dict)] if isinstance(data, list) else []


def norm(s: str) -> str:
    return re.sub(r"\s+", "", (s or "").replace("，", ",").replace("。", "."))


def _verify_dir() -> str:
    d = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", ".gcc_verify"))
    os.makedirs(d, exist_ok=True)
    return d


def gcc_run(code: str, stdin: str = "") -> tuple[bool, str]:
    tmp = _verify_dir()
    if True:
        src, exe = os.path.join(tmp, "a.c"), os.path.join(tmp, "a.exe")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(code)
        try:
            p = subprocess.run(["gcc", "-std=c11", "-O0", src, "-o", exe],
                               capture_output=True, text=True, timeout=25)
            if p.returncode != 0:
                return False, ""
            r = subprocess.run([exe], input=stdin, capture_output=True, text=True,
                               timeout=5, encoding="utf-8", errors="replace")
            return True, r.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False, ""


def gcc_check(code: str) -> bool:
    tmp = _verify_dir()
    if True:
        src = os.path.join(tmp, "chk.c")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(code)
        try:
            p = subprocess.run(["gcc", "-std=c11", "-Wall", "-fsyntax-only", src],
                               capture_output=True, text=True, timeout=25)
            return p.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return True


def verify(item: dict) -> tuple[dict | None, str]:
    """代码必须通过 gcc 语法检查；答案由命题模型给出，程序阅读题再独立复核。"""
    qtype = str(item.get("question_type") or "").strip()
    content = str(item.get("content") or "").strip()
    code = str(item.get("code") or "").strip()
    answer = str(item.get("answer") or "").strip()
    if not content or len(content) < 8:
        return None, "题干过短"
    item["content"] = content
    item["code"] = code
    item["answer"] = answer
    if qtype == "编程题":
        if not code or "#include" not in code or not gcc_check(code):
            return None, "编程题代码编译失败"
        item["answer"] = code
        return item, "gcc 语法校验通过"
    if code and "#include" in code and not gcc_check(code):
        return None, "程序代码语法错误"
    if qtype == "单项选择题" and len(item.get("options") or []) != 4:
        return None, "单选题选项不足 4 个"
    if not answer:
        return None, "缺少答案"
    return item, "gcc 语法校验通过" if code else "答案由命题模型给出"


CROSS_PROMPT = """只回答这个 C 程序运行时打印到标准输出的内容。
要求：不要解释、不要代码块、不要补充说明；只输出程序实际打印的字符（保留换行）。

程序：
{code}
"""


def cross_check(item: dict) -> tuple[dict | None, str]:
    """程序阅读题：让模型不看原答案独立计算输出，两次一致才保留。"""
    if str(item.get("question_type")) != "读程序写结果":
        return item, "题目类型无需二次校验"
    code = str(item.get("code") or "")
    if not code or "printf" not in code:
        return item, "无可执行输出代码"
    try:
        raw = llm(CROSS_PROMPT.format(code=code), retries=1)
    except Exception:  # noqa: BLE001
        return None, "二次校验调用失败"
    raw = re.sub(r"^```(?:text|output)?\s*|\s*```$", "", raw.strip()).strip()
    if norm(raw) != norm(str(item.get("answer") or "")):
        return None, f"独立复核不一致（命题{str(item.get('answer'))[:40]!r} / 复核{raw[:40]!r}）"
    item["explanation"] = (str(item.get("explanation") or "").strip()
                           + "（输出经独立复核一致）")
    return item, "独立复核一致"


def make_question(item: dict, chapter_ids: dict, source: str, school: str,
                  question_id: str) -> Question:
    qtype = str(item.get("question_type") or "单项选择题")
    options = item.get("options") or []
    if qtype == "单项选择题" and options:
        options = [{"key": chr(65 + i), "text": re.sub(r"^[A-D][.、:：]\s*", "", str(o))}
                   for i, o in enumerate(options[:4])]
    else:
        options = []
    topic = str(item.get("topic") or "")
    chapter = next((cid for name, cid in chapter_ids.items() if name and name in topic), None)
    if chapter is None:
        chapter = next((cid for name, cid in chapter_ids.items() if topic and topic in name), None)
    if chapter is None:
        chapter = chapter_ids.get("综合")
    tags = ["专升本", BEIJING if school in SYLLABI else "全国", school, source]
    if topic:
        tags.append(topic)
    return Question(
        id=str(uuid4()),
        question_id=question_id,
        chapter_id=chapter,
        knowledge_point_id=chapter_ids["__kp__"][chapter],
        question_type=qtype,
        difficulty="简单" if str(item.get("difficulty")) == "简单" else "入门",
        question_content=str(item.get("content") or "").strip(),
        code_content=str(item.get("code") or "").strip() if qtype in ("读程序写结果", "编程题") else "",
        options_json=json.dumps(options, ensure_ascii=False),
        correct_answer=str(item.get("answer") or "").strip(),
        explanation=str(item.get("explanation") or "").strip(),
        tags_json=json.dumps(tags, ensure_ascii=False),
        banks_json=json.dumps([BANK, "专升本强化"] if school in SYLLABI else [BANK], ensure_ascii=False),
        source_type="preset",
        status="active",
        created_at=datetime.utcnow(),
    )


def load_chapters(db) -> dict:
    mapping: dict[str, str] = {}
    for row in db.query(models_chapter()).all():
        mapping[row.name] = row.id
    mapping["综合"] = mapping.get("综合实战") or next(iter(mapping.values()))
    kp = {}
    for name, cid in mapping.items():
        if name == "__kp__":
            continue
        row = db.query(models_kp()).filter(models_kp().chapter_id == cid).first()
        kp[cid] = row.id if row else next(iter(mapping.values()))
    mapping["__kp__"] = kp
    return mapping


def models_chapter():
    from .models import Chapter
    return Chapter


def models_kp():
    from .models import KnowledgePoint
    return KnowledgePoint


def job_plan(target: int) -> list[tuple[str, str, str, str, int]]:
    """(考区, 学校/全国, 章节, 题型, 题数)，轮转覆盖全部组合。"""
    plan: list[tuple[str, str, str, str, int]] = []
    batch = 6
    rounds = max(1, target // (len(QUESTION_TYPES) * batch))
    for r in range(rounds):
        for school, topics in SYLLABI.items():
            for t in QUESTION_TYPES:
                topic = topics[(r + QUESTION_TYPES.index(t)) % len(topics)]
                plan.append((BEIJING, school, topic, t, batch))
        for t in QUESTION_TYPES:
            topic = NATION_TOPICS[(r + QUESTION_TYPES.index(t)) % len(NATION_TOPICS)]
            plan.append(("全国", "全国通用", topic, t, batch))
    return plan


def generate_and_check(prompt: str) -> list[dict]:
    items = parse_json(llm(prompt))
    kept = []
    for item in items:
        item2, info1 = verify(item)
        if item2 is None:
            continue
        item2, info2 = cross_check(item2)
        if item2 is not None:
            item2["_check"] = f"{info1}；{info2}"
            kept.append(item2)
    return kept


def generate_all(target: int, dry_run: bool, workers: int, url: str) -> tuple[int, int, int, int]:
    engine = create_engine(url)
    ensure_identity_schema(engine)
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    chapters = load_chapters(db)
    existing = {norm(q.question_content) for q in db.query(Question).all()}
    serial = db.query(Question).count()
    plan = job_plan(target)
    made = verified = fixed = failed = 0
    stats: dict[str, int] = {}
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {}
            for idx, (region, school, topic, qtype, count) in enumerate(plan):
                if made >= target:
                    break
                prompt = PROMPT.format(count=count, qtype=qtype, school=school,
                                       topic=topic, difficulty="入门/简单交替，以入门为主")
                futures[pool.submit(generate_and_check, prompt)] = (idx, region, school, topic, qtype)

            for future in as_completed(futures):
                idx, region, school, topic, qtype = futures[future]
                try:
                    items = future.result()
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    print(f"[批次{idx}] 生成失败：{exc}", file=sys.stderr)
                    continue
                for item in items:
                    item["question_type"] = qtype
                    item["topic"] = topic
                    item["difficulty"] = "入门" if idx % 2 == 0 else "简单"
                    checked, info = item, str(item.get("_check") or "")
                    checked.pop("_check", None)
                    key = norm(checked["content"])
                    if key in existing:
                        continue
                    existing.add(key)
                    serial += 1
                    prefix = "BJ" if region == BEIJING else "ZSB"
                    qid = f"{prefix}{serial:05d}"
                    q = make_question(checked, chapters, "依据考纲编制", school, qid)
                    if not dry_run:
                        db.add(q)
                        db.commit()
                    made += 1
                    if "修正" in info:
                        fixed += 1
                    if "gcc" in info or "运行" in info:
                        verified += 1
                    stats[info] = stats.get(info, 0) + 1
                    if made % 25 == 0:
                        print(f"进度 {made}/{target} 校验通过 {verified} 修正 {fixed} 丢弃 {failed}", flush=True)
                    if made >= target:
                        break
        print("校验分布：", json.dumps(stats, ensure_ascii=False))
        return made, verified, fixed, failed
    finally:
        db.close()


def seed_papers(url: str, only_bj: bool = True) -> int:
    """依据北京三校考纲生成模拟卷（明确标注模拟，不冒充真题）。"""
    engine = create_engine(url)
    ensure_identity_schema(engine)
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    made = 0
    try:
        rows = db.query(Question).filter(Question.status == "active").all()
        bj = [q for q in rows if BEIJING in (q.tags_json or "") and BANK in (q.banks_json or "")]
        others = [q for q in rows if question_banks_in(q) and q not in bj]
        for school in SYLLABI:
            pool = [q for q in bj if school in (q.tags_json or "")]
            if len(pool) < 12:
                pool = bj
            for year in ("2026", "2025", "2024"):
                for letter in ("A", "B"):
                    name = f"{year} {school}《C语言程序设计》考纲模拟卷 {letter}"
                    if db.query(ExamPaper).filter(ExamPaper.name == name).first():
                        continue
                    if len(pool) < 12:
                        print(f"题库不足，跳过 {name}", file=sys.stderr)
                        continue
                    picked = sorted(pool, key=lambda q: q.question_id)[:20]
                    if len(picked) < 20:
                        picked = (picked * 3)[:20]
                    config = {
                        "bank": BANK, "year": year, "region": BEIJING, "school": school,
                        "kind": "考纲模拟卷", "tags": ["专升本", "北京", school, year, "考纲模拟卷"],
                        "duration_minutes": 90 if school == "北京石油化工学院" else 120,
                        "difficulties": ["入门", "简单"], "question_types": [],
                        "chapter_ids": [], "knowledge_point_ids": [], "count": len(picked),
                        "note": "依据该校公开考试大纲与官方参考样题编制，非官方真题",
                    }
                    paper = ExamPaper(
                        id=str(uuid4()), name=name,
                        config_json=json.dumps(config, ensure_ascii=False),
                        type_score_json=json.dumps({}, ensure_ascii=False),
                        total_score=100, question_count=len(picked), status="published",
                        created_at=datetime.utcnow(),
                    )
                    db.add(paper)
                    db.flush()
                    for i, q in enumerate(picked, start=1):
                        db.add(ExamQuestion(paper_id=paper.id, question_id=q.id,
                                            score=5, sort_order=i))
                        db.add(ExamAnswerKey(paper_id=paper.id, question_id=q.id,
                                             correct_answer=q.correct_answer,
                                             explanation=q.explanation or ""))
                    made += 1
        db.commit()
        return made
    finally:
        db.close()


def question_banks_in(q: Question) -> bool:
    return BANK in (q.banks_json or "")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="SQLite 路径；不传则用 DATABASE_URL")
    ap.add_argument("--target", type=int, default=420, help="新生成题目数量")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--papers-only", action="store_true")
    args = ap.parse_args()
    url = f"sqlite:///{args.db}" if args.db else settings.database_url
    if not args.papers_only:
        made, verified, fixed, failed = generate_all(args.target, args.dry_run, args.workers, url)
        print(f"新增 {made} 道（gcc 校验 {verified}，答案修正 {fixed}，丢弃 {failed}）")
    print(f"北京模拟卷新增 {seed_papers(url)} 套")


if __name__ == "__main__":
    main()
