# -*- coding: utf-8 -*-
"""联网排行榜：仅统计真实注册账号的实时学习/练习/考试记录（无任何虚拟账号）。"""
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import Integer, func
from sqlalchemy.orm import Session

from .. import models
from ..auth import get_current_user
from ..database import get_db

router = APIRouter(prefix="/api/leaderboard", tags=["leaderboard"])

MIN_ATTEMPTS = 5  # 正确率榜满 5 题后获得正式上榜资格，避免 1 题 100% 霸榜


def _is_real_account(u: models.User) -> bool:
    sid = (u.student_id or "").strip()
    name = (u.real_name or "").strip()
    if not sid or not name:
        return False
    if sid.upper().startswith("DEMO") or name.startswith("演示·"):
        return False
    return True


def _display_name(u: models.User) -> str:
    name = (u.real_name or "").strip()
    sid = (u.student_id or u.username or "").strip()
    if name and sid:
        return f"{name}（{sid[-4:]}）"
    return name or sid or "同学"


def _aggregate(db: Session, current_user: models.User) -> dict[str, dict]:
    users = db.query(models.User).filter(models.User.status == "active").all()
    real_users = [u for u in users if _is_real_account(u) or u.id == current_user.id]
    stats: dict[str, dict] = {
        u.id: {
            "user_id": u.id,
            "name": _display_name(u),
            "school": u.school or "",
            "major": u.major or "",
            "level": u.level or 1,
            "duration": 0,
            "answered": 0,
            "correct": 0,
            "graded": 0,
        }
        for u in real_users
    }

    for row in db.query(
        models.LearningRecord.user_id,
        func.coalesce(func.sum(models.LearningRecord.duration_seconds), 0),
    ).group_by(models.LearningRecord.user_id).all():
        if row[0] in stats:
            stats[row[0]]["duration"] += int(row[1] or 0)

    for row in db.query(
        models.PracticeSession.user_id,
        func.coalesce(func.sum(models.PracticeAnswer.time_spent_seconds), 0),
        func.count(models.PracticeAnswer.id),
        func.sum(func.cast(models.PracticeAnswer.is_correct, Integer)),
        func.count(models.PracticeAnswer.is_correct),
    ).join(models.PracticeAnswer, models.PracticeAnswer.session_id == models.PracticeSession.id
           ).group_by(models.PracticeSession.user_id).all():
        if row[0] not in stats:
            continue
        s = stats[row[0]]
        s["duration"] += int(row[1] or 0)
        s["answered"] += int(row[2] or 0)
        s["graded"] += int(row[4] or 0)
        s["correct"] += int(row[3] or 0)

    for row in db.query(
        models.ExamSession.user_id,
        func.coalesce(func.sum(models.ExamSession.time_used_seconds), 0),
        func.count(models.ExamAnswer.id),
        func.sum(func.cast(models.ExamAnswer.is_correct, Integer)),
        func.count(models.ExamAnswer.is_correct),
    ).join(models.ExamAnswer, models.ExamAnswer.session_id == models.ExamSession.id
           ).group_by(models.ExamSession.user_id).all():
        if row[0] not in stats:
            continue
        s = stats[row[0]]
        s["duration"] += int(row[1] or 0)
        s["answered"] += int(row[2] or 0)
        s["graded"] += int(row[4] or 0)
        s["correct"] += int(row[3] or 0)

    for s in stats.values():
        s["accuracy"] = round(s["correct"] / s["graded"] * 100, 1) if s["graded"] else 0.0
        s["duration_minutes"] = round(s["duration"] / 60)
        s["qualified"] = s["graded"] >= MIN_ATTEMPTS
    return stats


@router.get("", response_model=dict)
def leaderboard(
    type: str = Query("duration", pattern="^(duration|accuracy|count)$"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    stats = _aggregate(db, user)
    eligible = list(stats.values())
    if type == "accuracy":
        key = lambda s: (s["qualified"], s["accuracy"], s["graded"], s["level"])
        unit = "%"
    elif type == "count":
        key = lambda s: (s["answered"], s["correct"], s["duration"], s["level"])
        unit = "题"
    else:
        key = lambda s: (s["duration"], s["answered"], s["level"])
        unit = "分钟"

    ranked = sorted(eligible, key=key, reverse=True)
    top = []
    for idx, s in enumerate(ranked[:limit], start=1):
        value = s["duration_minutes"] if type == "duration" else (
            s["accuracy"] if type == "accuracy" else s["answered"]
        )
        top.append({**s, "rank": idx, "value": value, "is_me": s["user_id"] == user.id})

    mine = next((i for i, s in enumerate(ranked) if s["user_id"] == user.id), -1)
    me = None
    if mine >= 0:
        s = ranked[mine]
        value = s["duration_minutes"] if type == "duration" else (
            s["accuracy"] if type == "accuracy" else s["answered"]
        )
        me = {**s, "rank": mine + 1, "value": value, "is_me": True}

    return {
        "type": type,
        "unit": unit,
        "min_attempts": MIN_ATTEMPTS,
        "total_participants": len(ranked),
        "items": top,
        "me": me,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }
