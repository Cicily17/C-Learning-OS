# -*- coding: utf-8 -*-
"""扩充北京专升本往年真题/高频题并重建北京专升本试卷。

用法（在 backend 目录执行）：
    .venv\\Scripts\\python.exe -m app.seed_zsb_bj_past --verify-gcc --rebuild-papers
"""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from . import models
from .config import settings
from .migrate_identity import ensure_identity_schema
from .zsb_bj_past_data import BIPT, BJ_PAST_QUESTIONS, BUU, NCUT

COMPILATION_PAPERS = [
    ("北京联合大学《程序设计基础》往年真题汇编卷", BUU, "往年真题汇编", 120),
    ("北京石油化工学院《计算机程序设计基础》往年真题汇编卷", BIPT, "往年真题汇编", 90),
    ("北方工业大学《C语言程序设计》官方样题与真题汇编卷", NCUT, "往年真题汇编", 120),
    ("北京专升本《C语言》历年高频真题综合卷", "", "往年真题汇编", 120),
]


def _gcc_syntax_check(code: str, label: str) -> tuple[bool, str]:
    gcc = shutil.which("gcc")
    if not gcc:
        return False, "未找到 gcc，无法执行 C11 语法校验"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".c", encoding="utf-8", delete=False) as tf:
        tf.write(code)
        src_path = Path(tf.name)
    try:
        proc = subprocess.run(
            [gcc, "-std=c11", "-Wall", "-Wextra", "-fsyntax-only", str(src_path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if proc.returncode != 0:
            return False, f"{label} 编译失败:\n{proc.stderr.strip()}"
        return True, ""
    finally:
        src_path.unlink(missing_ok=True)


def verify_gcc(items: list[dict]) -> list[str]:
    errors: list[str] = []
    checked = 0
    for item in items:
        qid = item["question_id"]
        if item["question_type"] == "编程题" and item.get("correct_answer"):
            ok, msg = _gcc_syntax_check(item["correct_answer"], f"{qid} correct_answer")
            checked += 1
            if not ok:
                errors.append(msg)
        elif item["question_type"] == "读程序写结果" and item.get("code_content"):
            ok, msg = _gcc_syntax_check(item["code_content"], f"{qid} code_content")
            checked += 1
            if not ok:
                errors.append(msg)
        elif item["question_type"] == "程序填空" and item.get("code_content"):
            filled = re.sub(r"/\*\s*①\s*\*/", item["correct_answer"], item["code_content"])
            ok, msg = _gcc_syntax_check(filled, f"{qid} filled_code")
            checked += 1
            if not ok:
                errors.append(msg)
    print(f"北京真题 gcc C11 校验完成：共检查 {checked} 段代码，错误 {len(errors)} 段")
    return errors


def seed_questions(url: str) -> tuple[int, int]:
    engine = create_engine(url)
    ensure_identity_schema(engine)
    models.Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    inserted = 0
    updated = 0
    try:
        chapters = {c.code: c for c in db.query(models.Chapter).all()}
        kps = {k.code: k for k in db.query(models.KnowledgePoint).all()}
        if not chapters or not kps:
            raise RuntimeError("数据库缺少基础章节或知识点，请先执行 python -m app.seed")

        for item in BJ_PAST_QUESTIONS:
            ch = chapters.get(item["chapter_code"])
            kp = kps.get(item["kp_code"])
            if not ch or not kp:
                raise RuntimeError(f"找不到章节或知识点: {item['question_id']} -> {item['chapter_code']}/{item['kp_code']}")

            banks = ["专升本", "本科"]
            if item["question_type"] == "编程题":
                banks = ["leetcode", "专升本", "本科"]

            options_json = json.dumps(item.get("options", []), ensure_ascii=False)
            tags_json = json.dumps(item["tags"], ensure_ascii=False)
            banks_json = json.dumps(banks, ensure_ascii=False)

            existing = db.query(models.Question).filter(
                models.Question.question_id == item["question_id"]
            ).first()
            if existing:
                existing.chapter_id = ch.id
                existing.knowledge_point_id = kp.id
                existing.question_type = item["question_type"]
                existing.difficulty = item["difficulty"]
                existing.question_content = item["question_content"]
                existing.code_content = item.get("code_content", "")
                existing.options_json = options_json
                existing.correct_answer = item["correct_answer"]
                existing.explanation = item.get("explanation", "")
                existing.score = int(item.get("score", 2))
                existing.tags_json = tags_json
                existing.banks_json = banks_json
                existing.status = "active"
                updated += 1
            else:
                db.add(models.Question(
                    id=str(uuid4()),
                    question_id=item["question_id"],
                    chapter_id=ch.id,
                    knowledge_point_id=kp.id,
                    question_type=item["question_type"],
                    difficulty=item["difficulty"],
                    question_content=item["question_content"],
                    code_content=item.get("code_content", ""),
                    options_json=options_json,
                    correct_answer=item["correct_answer"],
                    explanation=item.get("explanation", ""),
                    score=int(item.get("score", 2)),
                    tags_json=tags_json,
                    banks_json=banks_json,
                    source_type="preset",
                    status="active",
                ))
                inserted += 1
        db.commit()
        return inserted, updated
    finally:
        db.close()


def _pick_balanced(pool: list[models.Question], seed_key: str, count: int = 20) -> list[models.Question]:
    """按固定随机种子分层抽取覆盖多题型的 20 道北京试题。"""
    rng = random.Random(seed_key)
    by_type: dict[str, list[models.Question]] = {}
    for q in pool:
        by_type.setdefault(q.question_type, []).append(q)
    for rows in by_type.values():
        rows.sort(key=lambda x: x.question_id)
        rng.shuffle(rows)

    quotas = [("单项选择题", 8), ("读程序写结果", 4), ("填空题", 3), ("程序填空", 2), ("判断题", 1), ("编程题", 2)]
    picked: list[models.Question] = []
    used_ids: set[str] = set()
    for qtype, qcount in quotas:
        for q in by_type.get(qtype, [])[:qcount]:
            if q.id not in used_ids:
                picked.append(q)
                used_ids.add(q.id)

    remaining = [q for q in sorted(pool, key=lambda x: x.question_id) if q.id not in used_ids]
    rng.shuffle(remaining)
    for q in remaining:
        if len(picked) >= count:
            break
        picked.append(q)
        used_ids.add(q.id)
    return picked[:count]


def _set_paper_questions(db, paper: models.ExamPaper, picked: list[models.Question]) -> None:
    db.query(models.ExamQuestion).filter(models.ExamQuestion.paper_id == paper.id).delete()
    db.query(models.ExamAnswerKey).filter(models.ExamAnswerKey.paper_id == paper.id).delete()

    # 让总分精确等于 100 分
    n = len(picked)
    base_score = 100 // n if n else 5
    rem = 100 - base_score * n
    for i, q in enumerate(picked, start=1):
        sc = base_score + (1 if i <= rem else 0)
        db.add(models.ExamQuestion(paper_id=paper.id, question_id=q.id, score=sc, sort_order=i))
        db.add(models.ExamAnswerKey(
            paper_id=paper.id,
            question_id=q.id,
            correct_answer=q.correct_answer,
            explanation=q.explanation or "",
        ))
    paper.question_count = n
    paper.total_score = 100


def rebuild_beijing_papers(url: str) -> tuple[int, int]:
    """用扩充后的北京题库刷新 18 套三校考纲模拟卷，并补充 4 套往年真题汇编卷。"""
    engine = create_engine(url)
    db = sessionmaker(bind=engine)()
    refreshed = 0
    created = 0
    try:
        rows = db.query(models.Question).filter(models.Question.status == "active").all()
        bj_all = [q for q in rows if "北京" in (q.tags_json or "") and "专升本" in (q.banks_json or "")]
        if len(bj_all) < 20:
            raise RuntimeError(f"北京专升本可用题不足 20 道（当前 {len(bj_all)}）")

        # 1. 刷新已有 18 套北京考纲模拟卷，使其每套都有差异化题目
        for paper in db.query(models.ExamPaper).all():
            try:
                cfg = json.loads(paper.config_json or "{}")
            except (ValueError, TypeError):
                cfg = {}
            if cfg.get("region") != "北京" or cfg.get("kind") == "往年真题汇编":
                continue
            school = cfg.get("school", "")
            school_pool = [q for q in bj_all if school and school in (q.tags_json or "")]
            pool = school_pool if len(school_pool) >= 20 else bj_all
            picked = _pick_balanced(pool, seed_key=paper.name, count=20)
            _set_paper_questions(db, paper, picked)
            refreshed += 1

        # 2. 创建或更新 4 套往年真题汇编卷
        for name, school, kind, minutes in COMPILATION_PAPERS:
            pool = [q for q in bj_all if (not school or school in (q.tags_json or ""))]
            if len(pool) < 20:
                pool = bj_all
            picked = _pick_balanced(pool, seed_key=name, count=20)
            paper = db.query(models.ExamPaper).filter(models.ExamPaper.name == name).first()
            config = {
                "bank": "专升本",
                "year": "历年汇编",
                "region": "北京",
                "school": school or "北京三校联考汇编",
                "kind": kind,
                "tags": ["专升本", "北京", school or "综合", "往年真题汇编"],
                "duration_minutes": minutes,
                "difficulties": ["入门", "简单", "中等"],
                "question_types": [],
                "chapter_ids": [],
                "knowledge_point_ids": [],
                "count": len(picked),
                "note": "依据北京专升本公开参考样题及往年高频真题回忆汇编",
            }
            if not paper:
                paper = models.ExamPaper(
                    id=str(uuid4()),
                    name=name,
                    config_json=json.dumps(config, ensure_ascii=False),
                    type_score_json=json.dumps({}, ensure_ascii=False),
                    total_score=100,
                    question_count=len(picked),
                    status="published",
                    created_at=datetime.utcnow(),
                )
                db.add(paper)
                db.flush()
                created += 1
            else:
                paper.config_json = json.dumps(config, ensure_ascii=False)
                refreshed += 1
            _set_paper_questions(db, paper, picked)

        db.commit()
        return refreshed, created
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="扩充北京专升本题库并重建试卷")
    parser.add_argument("--db", help="SQLite 路径；不传则用 DATABASE_URL")
    parser.add_argument("--verify-gcc", action="store_true", help="用 gcc -std=c11 校验全部 C 代码")
    parser.add_argument("--rebuild-papers", action="store_true", help="刷新 18 套模拟卷并生成 4 套汇编卷")
    args = parser.parse_args()

    if args.verify_gcc:
        errs = verify_gcc(BJ_PAST_QUESTIONS)
        if errs:
            for e in errs:
                print(e, file=sys.stderr)
            sys.exit(1)

    url = f"sqlite:///{args.db}" if args.db else settings.database_url
    ins, upd = seed_questions(url)
    print(f"北京专升本题库同步完成：新增 {ins} 道，更新 {upd} 道。")
    if args.rebuild_papers:
        ref, cre = rebuild_beijing_papers(url)
        print(f"北京专升本试卷更新完成：刷新 {ref} 套，新增汇编卷 {cre} 套。")


if __name__ == "__main__":
    main()
