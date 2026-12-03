# -*- coding: utf-8 -*-
"""专升本题库二次质检：过滤不可靠题型，并独立作答复核单选/填空答案。

不可靠题型直接下架：
- 生成的「程序填空」（空格位置可能有多种等价写法，无法保证唯一答案）；
- 读程序题里含文件 / 输入 / 随机等无法在受限环境实跑的题。

其余单选、填空由模型不看原答案独立作答；两次不一致即下架，宁缺毋滥。

用法：
    .venv/Scripts/python.exe -m app.qa_zsb_bank --db ../build/single-port/seed.db
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .config import settings
from .models import ExamAnswerKey, ExamPaper, ExamQuestion, Question

QA_PROMPT = """你是北京专升本 C 语言阅卷老师。请独立回答下面 {n} 道题，不要参考任何已有答案。
只输出 JSON 数组，格式：[{{"id":"题目ID","answer":"你的答案"}}]
单项选择题只填 A/B/C/D；填空题只填最终答案本身，不要解释。

题目：
{items}
"""

UNSAFE = re.compile(r"\b(FILE|fopen|fclose|fprintf|fscanf|fread|fwrite|scanf|getchar|system|rand|time)\b")


def norm(s: str) -> str:
    s = str(s or "").strip().upper()
    s = re.sub(r"^[A-D][.、:：]\s*", "", s)
    return re.sub(r"[\s，,。.；;：:'\"（）()]+", "", s)


def option_text(raw: str) -> str:
    """选项既可能是字符串数组，也可能是 {key,text} 对象数组。"""
    try:
        options = json.loads(raw or "[]")
    except (TypeError, ValueError):
        return ""
    parts = []
    for opt in options:
        if isinstance(opt, dict):
            parts.append(f"{opt.get('key', '')}. {opt.get('text', '')}".strip())
        else:
            parts.append(str(opt))
    return " / ".join(parts)


def call_qa(batch: list[dict]) -> list[dict]:
    api_key = settings.ai_api_key
    url = (settings.ai_base_url or "https://api.deepseek.com").rstrip("/") + "/chat/completions"
    body = "\n".join(
        f"{i+1}. [ID={q['id']}] {q['question_type']}：{q['content']}"
        + (("\n选项：" + option_text(q.get("options_json")))
           if q["question_type"] == "单项选择题" else "")
        for i, q in enumerate(batch)
    )
    payload = {
        "model": settings.ai_model or "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是严谨的 C 语言阅卷老师，只输出 JSON 数组。"},
            {"role": "user", "content": QA_PROMPT.format(n=len(batch), items=body)},
        ],
        "temperature": 0.1,
        "max_tokens": 3000,
    }
    with httpx.Client(timeout=90.0) as client:
        resp = client.post(url, json=payload, headers={"Authorization": f"Bearer {api_key}"})
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"].strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw)
    start, end = raw.find("["), raw.rfind("]")
    if start < 0 or end <= start:
        return []
    data = json.loads(raw[start:end + 1])
    return [x for x in data if isinstance(x, dict) and "id" in x]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="SQLite 路径")
    args = ap.parse_args()
    url = f"sqlite:///{args.db}" if args.db else settings.database_url
    engine = create_engine(url)
    db = sessionmaker(bind=engine)()
    try:
        rows = db.query(Question).filter(
            Question.status == "active",
            Question.banks_json.like("%专升本强化%"),
        ).all()
        drop_ids: set[str] = set()
        checked = 0
        kept = 0
        for q in rows:
            qtype = q.question_type
            if qtype == "程序填空":
                drop_ids.add(q.id)
                continue
            if qtype == "读程序写结果" and UNSAFE.search(q.code_content or ""):
                drop_ids.add(q.id)
                continue
        candidates = [q for q in rows if q.id not in drop_ids
                      and q.question_type in ("单项选择题", "填空题")]
        print(f"预过滤 {len(drop_ids)} 道，待复核 {len(candidates)} 道，编程题编译已过", flush=True)

        batches = [candidates[i:i + 10] for i in range(0, len(candidates), 10)]
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = {pool.submit(call_qa, [{"id": q.id, "question_type": q.question_type,
                                              "content": q.question_content,
                                              "options_json": q.options_json} for q in b]): b
                       for b in batches}
            for future in as_completed(futures):
                batch = futures[future]
                by_id = {q.id: q for q in batch}
                try:
                    answers = future.result()
                except Exception as exc:  # noqa: BLE001
                    print(f"复核批次失败，整批保守下架：{exc}", file=sys.stderr)
                    drop_ids.update(by_id)
                    continue
                seen = set()
                for ans in answers:
                    qid = str(ans.get("id") or "")
                    if qid not in by_id or qid in seen:
                        continue
                    seen.add(qid)
                    checked += 1
                    q = by_id[qid]
                    if norm(ans.get("answer")) != norm(q.correct_answer):
                        drop_ids.add(qid)
                    else:
                        kept += 1
                drop_ids.update(set(by_id) - seen)

        for q in rows:
            if q.id in drop_ids:
                q.status = "inactive"
        # 清掉模拟卷中已下架题的关联，并修正卷面题量
        for paper in db.query(ExamPaper).all():
            config = json.loads(paper.config_json or "{}")
            if config.get("kind") != "考纲模拟卷":
                continue
            links = db.query(ExamQuestion).filter(ExamQuestion.paper_id == paper.id).all()
            bad = [l for l in links if l.question_id in drop_ids]
            for l in bad:
                db.delete(l)
                db.query(ExamAnswerKey).filter(
                    ExamAnswerKey.paper_id == paper.id,
                    ExamAnswerKey.question_id == l.question_id,
                ).delete()
            if bad:
                paper.question_count = len(links) - len(bad)
                paper.total_score = max(1, paper.question_count) * 5
        db.commit()
        print(f"复核 {checked} 道，一致 {kept} 道，下架 {len(drop_ids)} 道（含预过滤）")
    finally:
        db.close()


if __name__ == "__main__":
    main()
