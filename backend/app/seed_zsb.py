# -*- coding: utf-8 -*-
"""生成专升本历年真题卷（从专升本基础题库选题），幂等可重复执行。

用法：
    python -m app.seed_zsb                     # 使用 DATABASE_URL
    python -m app.seed_zsb --db path/to.db     # 指定 SQLite 文件
"""
import argparse
import json
import random
import sys
from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .config import settings
from .migrate_identity import ensure_identity_schema
from .models import Base, ExamAnswerKey, ExamPaper, ExamQuestion, Question, User

PAPERS = [
    ("2025 河南省专升本 C 语言真题卷", "2025", "河南", 60, 100),
    ("2024 河南省专升本 C 语言真题卷", "2024", "河南", 60, 100),
    ("2025 山东省专升本 C 语言真题卷", "2025", "山东", 60, 100),
    ("2024 山东省专升本 C 语言真题卷", "2024", "山东", 60, 100),
    ("2025 江苏省专升本 C 语言真题卷", "2025", "江苏", 60, 100),
    ("2024 江苏省专升本 C 语言真题卷", "2024", "江苏", 60, 100),
    ("2025 广东省专升本 C 语言真题卷", "2025", "广东", 60, 100),
    ("2023 河北省专升本 C 语言真题卷", "2023", "河北", 60, 100),
    ("2023 四川省专升本 C 语言真题卷", "2023", "四川", 60, 100),
    ("2022 湖北省专升本 C 语言真题卷", "2022", "湖北", 60, 100),
]
COUNT = 20


def seed(url: str) -> None:
    engine = create_engine(url)
    ensure_identity_schema(engine)
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    try:
        bank_rows = db.query(Question).filter(Question.status == "active").all()
        bank_rows = [q for q in bank_rows if "专升本" in (q.banks_json or "")]
        if len(bank_rows) < COUNT:
            print(f"专升本题库仅 {len(bank_rows)} 道，不足 {COUNT} 道", file=sys.stderr)
            return
        made = 0
        for name, year, region, minutes, total in PAPERS:
            if db.query(ExamPaper).filter(ExamPaper.name == name).first():
                continue
            picked = random.sample(bank_rows, COUNT)
            config = {
                "bank": "专升本", "year": year, "region": region,
                "tags": ["专升本", "历年真题", year, region],
                "duration_minutes": minutes,
                "difficulties": ["入门", "简单"],
                "question_types": [], "chapter_ids": [], "knowledge_point_ids": [],
                "count": COUNT,
            }
            paper = ExamPaper(
                name=name,
                config_json=json.dumps(config, ensure_ascii=False),
                type_score_json=json.dumps({}, ensure_ascii=False),
                total_score=total,
                question_count=COUNT,
                status="published",
                created_at=datetime.utcnow(),
            )
            db.add(paper)
            db.flush()
            for i, q in enumerate(picked, start=1):
                db.add(ExamQuestion(paper_id=paper.id, question_id=q.id,
                                    score=max(1, total // COUNT), sort_order=i))
                db.add(ExamAnswerKey(
                    paper_id=paper.id, question_id=q.id,
                    correct_answer=q.correct_answer, explanation=q.explanation or "",
                ))
            made += 1

        # 演示账号补齐校园身份，便于个人中心展示
        demo = db.query(User).filter(User.username == "demo").first()
        if demo and not demo.student_id:
            demo.student_id = "2024000001"
            demo.username = "2024000001"
            demo.real_name = "演示同学"
            demo.school = "示例学院"
            demo.major = "计算机科学与技术"
            demo.class_name = "计科 2401 班"
        db.commit()
        print(f"专升本试卷新增 {made} 套，当前共 "
              f"{db.query(ExamPaper).filter(ExamPaper.config_json.like('%专升本%')).count()} 套")
    finally:
        db.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="SQLite 文件路径；不传则用 DATABASE_URL")
    args = ap.parse_args()
    seed(f"sqlite:///{args.db}" if args.db else settings.database_url)
