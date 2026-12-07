# -*- coding: utf-8 -*-
"""将谭浩强《C程序设计教程（第5版）》核心章节例题与作业同步到题库与知识课堂。

功能：
1. 将教材关键例题与课后作业幂等写入 `questions` 表（按 `question_id` 更新或插入）；
2. 将关键例题（kind="example"）同步写入对应知识点的 `examples_json`（供知识详情逐行拆解展示）；
3. 支持 `--verify-gcc` 对所有 C11 程序做 `gcc -std=c11 -Wall -Wextra -fsyntax-only` 校验；
4. 支持 `--from-json <path>` 导入用户提供的原题 JSON 文件，方便随时扩充或替换原题。

用法（在 backend 目录执行）：
    .venv\\Scripts\\python.exe -m app.seed_textbook_tan5 --verify-gcc
    .venv\\Scripts\\python.exe -m app.seed_textbook_tan5 --from-json app/textbook_import_template.json
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from . import models, question_banks
from .config import settings
from .textbook_tan5_data import (
    BOOK_TAG,
    BOOK_TITLE,
    EXAMPLE_TAG,
    HOMEWORK_TAG,
    STARTER_C11,
    SYNC_TAG,
    TEXTBOOK_ITEMS,
)


def _gcc_executable() -> str | None:
    return shutil.which("gcc")


def _gcc_syntax_check(code: str, label: str) -> tuple[bool, str]:
    gcc = _gcc_executable()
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
            return False, f"{label} 编译校验失败:\n{proc.stderr.strip()}"
        return True, proc.stderr.strip()
    finally:
        src_path.unlink(missing_ok=True)


def verify_all_c_code(items: list[dict]) -> list[str]:
    """用 gcc -std=c11 校验所有例题代码、编程题参考代码及分析题代码。"""
    errors: list[str] = []
    checked = 0
    for item in items:
        qid = item["question_id"]
        if item.get("example_code"):
            ok, msg = _gcc_syntax_check(item["example_code"], f"{qid} example_code")
            checked += 1
            if not ok:
                errors.append(msg)
        if item["question_type"] == "编程题" and item.get("correct_answer"):
            ok, msg = _gcc_syntax_check(item["correct_answer"], f"{qid} correct_answer")
            checked += 1
            if not ok:
                errors.append(msg)
        if item["question_type"] in ("程序结果分析题", "找错题") and item.get("code_content"):
            ok, msg = _gcc_syntax_check(item["code_content"], f"{qid} code_content")
            checked += 1
            if not ok:
                errors.append(msg)
    print(f"gcc C11 语法校验完成：共检查 {checked} 段代码，错误 {len(errors)} 段")
    return errors


def _build_banks(qtype: str, difficulty: str, tags: list[str]) -> list[str]:
    banks = set(question_banks.classify_banks(qtype, difficulty, tags))
    banks.add("本科")
    if difficulty in ("入门", "简单"):
        banks.add("专升本")
    return [k for k in question_banks.BANK_KEYS if k in banks]


def _merge_example_into_kp(kp: models.KnowledgePoint, item: dict) -> bool:
    """将教材例题幂等写入知识点的 examples_json，返回是否有更新。"""
    try:
        existing = json.loads(kp.examples_json or "[]")
        if not isinstance(existing, list):
            existing = []
    except (ValueError, TypeError):
        existing = []

    code = (item.get("example_code") or item.get("correct_answer") or "").strip()
    if not code:
        return False

    title = f"【教材例题】{item['title']}"
    entry = {
        "title": title,
        "code": code,
        "source": BOOK_TITLE,
        "book_chapter": item["book_chapter"],
        "question_id": item["question_id"],
    }

    for idx, cur in enumerate(existing):
        if isinstance(cur, dict) and (
            cur.get("question_id") == item["question_id"] or cur.get("title") == title
        ):
            if idx == 0 and cur == entry:
                return False
            existing.pop(idx)
            existing.insert(0, entry)
            kp.examples_json = json.dumps(existing, ensure_ascii=False)
            return True

    # 把教材例题排在最前面，确保打开知识点即优先展示教材同步例题
    existing.insert(0, entry)
    kp.examples_json = json.dumps(existing, ensure_ascii=False)
    return True


def seed_items(items: list[dict], db_url: str) -> tuple[int, int, int]:
    """幂等写入教材题目并同步例题至知识课堂。返回 (新增题数, 更新题数, 同步例题数)。"""
    engine = create_engine(db_url)
    models.Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    inserted = 0
    updated = 0
    kp_synced = 0
    try:
        chapters = {c.code: c for c in db.query(models.Chapter).all()}
        kps = {k.code: k for k in db.query(models.KnowledgePoint).all()}
        if not chapters or not kps:
            raise RuntimeError("数据库缺少基础章节或知识点，请先执行 python -m app.seed")

        for item in items:
            qid = item["question_id"]
            ch = chapters.get(item["chapter_code"])
            kp = kps.get(item["kp_code"])
            if not ch or not kp:
                raise RuntimeError(f"找不到章节或知识点映射: {qid} -> {item['chapter_code']}/{item['kp_code']}")

            kind = item.get("kind", "example")
            kind_tag = EXAMPLE_TAG if kind == "example" else HOMEWORK_TAG
            tags = [
                BOOK_TAG,
                SYNC_TAG,
                kind_tag,
                item["book_chapter"],
                item["title"],
            ]
            for extra in item.get("extra_tags", []):
                if extra not in tags:
                    tags.append(extra)

            banks = _build_banks(item["question_type"], item["difficulty"], tags)
            options_json = json.dumps(item.get("options", []), ensure_ascii=False)
            tags_json = json.dumps(tags, ensure_ascii=False)
            banks_json = json.dumps(banks, ensure_ascii=False)
            code_content = item.get("code_content")
            if code_content is None:
                code_content = STARTER_C11 if item["question_type"] == "编程题" else ""

            existing_q = db.query(models.Question).filter(models.Question.question_id == qid).first()
            if existing_q:
                existing_q.chapter_id = ch.id
                existing_q.knowledge_point_id = kp.id
                existing_q.question_type = item["question_type"]
                existing_q.difficulty = item["difficulty"]
                existing_q.question_content = item["question_content"]
                existing_q.code_content = code_content
                existing_q.options_json = options_json
                existing_q.correct_answer = item["correct_answer"]
                existing_q.explanation = item.get("explanation", "")
                existing_q.score = int(item.get("score", 2))
                existing_q.tags_json = tags_json
                existing_q.banks_json = banks_json
                existing_q.status = "active"
                updated += 1
            else:
                db.add(models.Question(
                    question_id=qid,
                    chapter_id=ch.id,
                    knowledge_point_id=kp.id,
                    question_type=item["question_type"],
                    difficulty=item["difficulty"],
                    question_content=item["question_content"],
                    code_content=code_content,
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

            if kind == "example" and _merge_example_into_kp(kp, item):
                kp_synced += 1

        db.commit()
        return inserted, updated, kp_synced
    finally:
        db.close()


def _load_json_items(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("JSON 顶层必须是题目对象数组")
    required = {"question_id", "kind", "book_chapter", "chapter_code", "kp_code",
                "title", "question_type", "difficulty", "question_content", "correct_answer"}
    for idx, item in enumerate(data, start=1):
        missing = required - set(item.keys())
        if missing:
            raise ValueError(f"第 {idx} 项缺少字段: {sorted(missing)}")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=f"导入{BOOK_TITLE}同步例题与作业")
    parser.add_argument("--db", help="SQLite 文件路径；不传则读 DATABASE_URL")
    parser.add_argument("--from-json", dest="from_json", help="从自定义 JSON 文件导入原题")
    parser.add_argument("--verify-gcc", action="store_true", help="使用 gcc -std=c11 校验所有 C 代码")
    args = parser.parse_args()

    items = _load_json_items(Path(args.from_json)) if args.from_json else TEXTBOOK_ITEMS
    if args.verify_gcc:
        errs = verify_all_c_code(items)
        if errs:
            for err in errs:
                print(err, file=sys.stderr)
            sys.exit(1)

    db_url = f"sqlite:///{args.db}" if args.db else settings.database_url
    inserted, updated, kp_synced = seed_items(items, db_url)
    print(
        f"同步完成（{BOOK_TITLE}）：新增 {inserted} 道，更新 {updated} 道，"
        f"知识课堂新增/更新例题 {kp_synced} 条。"
    )


if __name__ == "__main__":
    main()
