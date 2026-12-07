# -*- coding: utf-8 -*-
"""清理虚拟排行榜演示机器人、遗留测试账号及合成排行记录，仅保留真实注册账号数据。

用法（在 backend 目录执行）：
    .venv\\Scripts\\python.exe -m app.clean_virtual_rank
"""
from __future__ import annotations

import argparse

from sqlalchemy import create_engine, or_
from sqlalchemy.orm import sessionmaker

from . import models
from .config import settings


def _delete_user_tree(db, user_id: str) -> None:
    p_ids = [r.id for r in db.query(models.PracticeSession.id).filter(models.PracticeSession.user_id == user_id).all()]
    if p_ids:
        db.query(models.PracticeAnswer).filter(models.PracticeAnswer.session_id.in_(p_ids)).delete(synchronize_session=False)
        db.query(models.PracticeSession).filter(models.PracticeSession.id.in_(p_ids)).delete(synchronize_session=False)

    e_ids = [r.id for r in db.query(models.ExamSession.id).filter(models.ExamSession.user_id == user_id).all()]
    if e_ids:
        db.query(models.ExamAnswer).filter(models.ExamAnswer.session_id.in_(e_ids)).delete(synchronize_session=False)
        db.query(models.ExamSession).filter(models.ExamSession.id.in_(e_ids)).delete(synchronize_session=False)

    for tbl in (
        models.LearningRecord,
        models.WrongQuestion,
        models.UserProgress,
        models.UserDailyTask,
        models.UserAchievement,
        models.Favorite,
        models.ZsbCheckin,
    ):
        db.query(tbl).filter(tbl.user_id == user_id).delete(synchronize_session=False)

    db.query(models.User).filter(models.User.id == user_id).delete(synchronize_session=False)


def clean(url: str) -> tuple[int, int]:
    engine = create_engine(url)
    db = sessionmaker(bind=engine)()
    removed_users = 0
    cleaned_demo_records = 0
    try:
        # 1. 删除虚拟排行机器人（DEMO* / 演示·*）与遗留测试账号（无学号）
        bots = db.query(models.User).filter(
            or_(
                models.User.student_id.is_(None),
                models.User.student_id == "",
                models.User.student_id.ilike("DEMO%"),
                models.User.real_name.like("演示·%"),
            )
        ).all()
        for u in bots:
            _delete_user_tree(db, u.id)
            removed_users += 1

        # 2. 删除所有标记为 demo_rank 的合成学习/练习记录，以及演示登录账号的初始合成考试记录
        demo_records = db.query(models.LearningRecord).filter(
            models.LearningRecord.detail_json.like("%demo_rank%")
        ).all()
        for rec in demo_records:
            db.delete(rec)
            cleaned_demo_records += 1

        demo_practices = db.query(models.PracticeSession).filter(
            models.PracticeSession.config_json.like("%demo_rank%")
        ).all()
        for ps in demo_practices:
            db.query(models.PracticeAnswer).filter(models.PracticeAnswer.session_id == ps.id).delete(synchronize_session=False)
            db.delete(ps)
            cleaned_demo_records += 1

        demo_login = db.query(models.User).filter(models.User.student_id == "2024000001").first()
        if demo_login:
            # 清理 seed_demo_rank 为 2024000001 生成的合成考试（固定 total_score=100 且仅 8 题明细）
            for es in db.query(models.ExamSession).filter(models.ExamSession.user_id == demo_login.id).all():
                ans_count = db.query(models.ExamAnswer).filter(models.ExamAnswer.session_id == es.id).count()
                if ans_count == 8 and es.total_score == 100:
                    db.query(models.ExamAnswer).filter(models.ExamAnswer.session_id == es.id).delete(synchronize_session=False)
                    db.delete(es)
                    cleaned_demo_records += 1
            if cleaned_demo_records:
                demo_login.total_study_seconds = 0
                demo_login.exp = 0
                demo_login.level = 1

        db.commit()
        remaining = db.query(models.User).count()
        print(f"清理完成：移除虚拟/测试账号 {removed_users} 个，清理合成排行记录 {cleaned_demo_records} 条，剩余真实账号 {remaining} 个。")
        return removed_users, cleaned_demo_records
    finally:
        db.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="SQLite 文件路径；不传则读 DATABASE_URL")
    args = ap.parse_args()
    clean(f"sqlite:///{args.db}" if args.db else settings.database_url)
