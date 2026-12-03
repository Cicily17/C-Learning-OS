# -*- coding: utf-8 -*-
"""生成排行榜演示数据（只用于演示环境，账号名统一带「演示」前缀）。

用法：
    python -m app.seed_demo_rank --db path/to.db
"""
import argparse
import json
import random
from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .config import settings
from .migrate_identity import ensure_identity_schema
from .auth import hash_password
from .models import (
    Base, ExamAnswer, ExamPaper, ExamSession, LearningRecord, PracticeAnswer,
    PracticeSession, Question, User, uid,
)

DEMOS = [
    ("演示同学", "2024000001", "示例学院", "计算机科学与技术", "计科 2401 班", 320, 18, 92, 70),
    ("演示·林一鸣", "DEMO0002", "滨江职业技术学院", "计算机应用技术", "计科 2302 班", 690, 34, 82, 125),
    ("演示·周雨桐", "DEMO0003", "滨江职业技术学院", "软件技术", "软工 2401 班", 540, 27, 96, 110),
    ("演示·陈子昂", "DEMO0004", "江北师范学院", "计算机科学与技术", "计科 2201 班", 410, 22, 74, 90),
    ("演示·王佳宁", "DEMO0005", "江北师范学院", "网络工程技术", "网络 2303 班", 280, 15, 88, 75),
    ("演示·赵可欣", "DEMO0006", "示例学院", "大数据技术", "数据 2402 班", 190, 11, 68, 60),
]


def seed(url: str) -> None:
    engine = create_engine(url)
    ensure_identity_schema(engine)
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    rng = random.Random(2026)
    try:
        questions = db.query(Question).filter(Question.status == "active").all()
        questions = [q for q in questions if "专升本" in (q.banks_json or "")] or questions
        papers = db.query(ExamPaper).filter(ExamPaper.config_json.like("%专升本%")).all()
        if not questions or not papers:
            print("题库或试卷为空，跳过演示排行数据", file=__import__("sys").stderr)
            return

        now = datetime.utcnow()
        made = 0
        for name, sid, school, major, klass, minutes, count, accuracy, exp in DEMOS:
            user = db.query(User).filter(User.student_id == sid).first()
            if not user:
                user = User(
                    id=uid(), username=sid, student_id=sid, real_name=name,
                    school=school, major=major, class_name=klass,
                    password_hash=hash_password("demo1234"), role="student",
                    level=max(1, exp // 200 + 1), exp=exp,
                    total_study_seconds=minutes * 60, streak_days=rng.randint(1, 12),
                    status="active", created_at=now, updated_at=now,
                )
                db.add(user)
                db.flush()
            if db.query(PracticeSession).filter(PracticeSession.user_id == user.id).count():
                continue

            pool = rng.sample(questions, min(count, len(questions)))
            practice = PracticeSession(
                id=uid(), user_id=user.id, status="submitted",
                config_json=json.dumps({"bank": "专升本", "source": "demo_rank"}, ensure_ascii=False),
                started_at=now - timedelta(minutes=minutes),
                submitted_at=now - timedelta(minutes=max(1, minutes - 12)),
                time_limit_seconds=None, total_count=len(pool),
            )
            db.add(practice)
            db.flush()
            correct = 0
            for i, q in enumerate(pool):
                ok = rng.random() * 100 < accuracy
                if ok:
                    correct += 1
                db.add(PracticeAnswer(
                    id=uid(), session_id=practice.id, question_id=q.id,
                    user_answer=q.correct_answer if ok else "错误答案",
                    is_correct=ok, time_spent_seconds=rng.randint(12, 75) + i,
                ))
            practice.correct_count = correct
            practice.accuracy = round(correct / len(pool) * 100, 1)

            db.add(LearningRecord(
                id=uid(), user_id=user.id, record_type="knowledge",
                duration_seconds=int(minutes * 0.4 * 60),
                detail_json=json.dumps({"source": "demo_rank"}, ensure_ascii=False),
                created_at=now - timedelta(days=1),
            ))

            paper = papers[made % len(papers)]
            exam = ExamSession(
                id=uid(), user_id=user.id, paper_id=paper.id, status="submitted",
                started_at=now - timedelta(days=2), submitted_at=now - timedelta(days=2) + timedelta(minutes=45),
                time_used_seconds=45 * 60 + rng.randint(0, 600),
                total_score=100, correct_count=0,
            )
            db.add(exam)
            db.flush()
            exam_pool = rng.sample(questions, min(8, len(questions)))
            exam_correct = 0
            for q in exam_pool:
                ok = rng.random() * 100 < accuracy
                if ok:
                    exam_correct += 1
                db.add(ExamAnswer(
                    id=uid(), session_id=exam.id, question_id=q.id,
                    user_answer=q.correct_answer if ok else "错误答案", is_correct=ok,
                    score_obtained=5 if ok else 0,
                ))
            exam.correct_count = exam_correct
            exam.accuracy = round(exam_correct / len(exam_pool) * 100, 1)
            exam.obtained_score = exam_correct * 5
            made += 1
        db.commit()
        print(f"演示排行数据就绪：{made} 条练习 + {made} 条考试，用户 {db.query(User).count()} 人")
    finally:
        db.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="SQLite 文件路径；不传则用 DATABASE_URL")
    args = ap.parse_args()
    seed(f"sqlite:///{args.db}" if args.db else settings.database_url)
