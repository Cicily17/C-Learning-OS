# -*- coding: utf-8 -*-
"""专升本专栏：专项题库、历年试卷、每日打卡、专项练习/考试入口。"""
import json
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import models, question_banks
from ..question_view import safe_code_content
from ..auth import get_current_user
from ..database import get_db

router = APIRouter(prefix="/api/zsb", tags=["zsb"])

BANK = "专升本"


def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _zsb_rows(db: Session):
    rows = db.query(models.Question).filter(models.Question.status == "active").all()
    return [q for q in rows if question_banks.in_bank(q.banks_json, BANK)]


def _question_brief(q: models.Question, with_answer: bool = False) -> dict:
    data = {
        "id": q.id,
        "question_id": q.question_id,
        "question_type": q.question_type,
        "difficulty": q.difficulty,
        "question_content": q.question_content,
        "code_content": safe_code_content(q),
        "options_json": q.options_json or "[]",
        "tags_json": q.tags_json or "[]",
        "tags": json.loads(q.tags_json or "[]"),
        "score": q.score,
    }
    if with_answer:
        data["correct_answer"] = q.correct_answer
        data["explanation"] = q.explanation or ""
    return data


def _paper_out(paper: models.ExamPaper, attempts: int = 0) -> dict:
    config = {}
    try:
        config = json.loads(paper.config_json or "{}")
    except (ValueError, TypeError):
        pass
    return {
        "id": paper.id,
        "name": paper.name,
        "question_count": paper.question_count,
        "total_score": paper.total_score,
        "duration_minutes": config.get("duration_minutes", 60),
        "year": config.get("year", ""),
        "region": config.get("region", ""),
        "school": config.get("school", ""),
        "kind": config.get("kind", ""),
        "note": config.get("note", ""),
        "tags": config.get("tags", []),
        "created_at": paper.created_at.isoformat() if paper.created_at else "",
        "attempts": attempts,
    }


def _streak(dates: set[str]) -> int:
    if not dates:
        return 0
    day = datetime.now().date()
    if day.isoformat() not in dates:
        day = day - timedelta(days=1)
    n = 0
    while day.isoformat() in dates:
        n += 1
        day = day - timedelta(days=1)
    return n


@router.get("/overview", response_model=dict)
def overview(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    total = len(_zsb_rows(db))
    papers = db.query(models.ExamPaper).filter(models.ExamPaper.config_json.like(f"%{BANK}%")).all()
    mine = db.query(models.ZsbCheckin).filter(models.ZsbCheckin.user_id == user.id).all()
    dates = {r.checkin_date for r in mine}
    exp = sum(r.exp_gained or 0 for r in mine)
    return {
        "bank": BANK,
        "question_count": total,
        "paper_count": len(papers),
        "bj_question_count": sum(1 for q in _zsb_rows(db) if "北京" in (q.tags_json or "")),
        "bj_paper_count": sum(1 for p in papers if '"region": "北京"' in (p.config_json or "")),
        "checked_today": _today() in dates,
        "streak": _streak(dates),
        "total_checkins": len(mine),
        "exp_gained": exp,
        "last_checkins": sorted(dates)[-14:],
    }


@router.get("/papers", response_model=dict)
def papers(
    year: str = "",
    keyword: str = "",
    region: str = "",
    school: str = "",
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    rows = db.query(models.ExamPaper).filter(models.ExamPaper.config_json.like(f"%{BANK}%")).all()
    attempts = {
        r.paper_id: r.total for r in db.query(
            models.ExamSession.paper_id,
            func.count(models.ExamSession.id).label("total"),
        ).filter(models.ExamSession.user_id == user.id).group_by(models.ExamSession.paper_id).all()
    }
    items = [_paper_out(p, attempts.get(p.id, 0)) for p in rows]
    if region:
        items = [p for p in items if p["region"] == region]
    if school:
        items = [p for p in items if p["school"] == school]
    if year:
        items = [p for p in items if p["year"] == year]
    if keyword:
        kw = keyword.lower()
        items = [p for p in items if kw in p["name"].lower() or kw in (p["region"] or "").lower()]
    items.sort(key=lambda p: (p["year"], p["name"]), reverse=True)
    return {
        "items": items,
        "years": sorted({p["year"] for p in items if p["year"]}, reverse=True),
        "schools": sorted({p["school"] for p in items if p["school"]}),
    }


@router.get("/papers/{paper_id}", response_model=dict)
def paper_detail(
    paper_id: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    paper = db.query(models.ExamPaper).filter(models.ExamPaper.id == paper_id).first()
    if not paper or BANK not in (paper.config_json or ""):
        raise HTTPException(status_code=404, detail="试卷不存在")
    links = db.query(models.ExamQuestion).filter(models.ExamQuestion.paper_id == paper_id).order_by(
        models.ExamQuestion.sort_order
    ).all()
    qs = []
    for link in links:
        q = db.query(models.Question).filter(models.Question.id == link.question_id).first()
        if q:
            item = _question_brief(q, with_answer=True)
            item["paper_score"] = link.score
            qs.append(item)
    return {"paper": _paper_out(paper), "questions": qs}


@router.post("/papers/{paper_id}/practice", response_model=dict)
def practice_paper(
    paper_id: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """把历年真题卷转成一次练习会话，沿用练习结果/错题本链路。"""
    paper = db.query(models.ExamPaper).filter(models.ExamPaper.id == paper_id).first()
    if not paper or BANK not in (paper.config_json or ""):
        raise HTTPException(status_code=404, detail="试卷不存在")
    links = db.query(models.ExamQuestion).filter(models.ExamQuestion.paper_id == paper_id).order_by(
        models.ExamQuestion.sort_order
    ).all()
    if not links:
        raise HTTPException(status_code=409, detail="该试卷暂无题目")
    config = {
        "bank": BANK,
        "source": "zsb_paper",
        "paper_id": paper_id,
        "paper_name": paper.name,
        "chapter_ids": [], "knowledge_point_ids": [], "difficulties": [], "question_types": [],
        "count": len(links),
    }
    session = models.PracticeSession(
        user_id=user.id,
        config_json=json.dumps(config, ensure_ascii=False),
        total_count=len(links),
        time_limit_seconds=None,
    )
    db.add(session)
    db.flush()
    for link in links:
        db.add(models.PracticeAnswer(session_id=session.id, question_id=link.question_id))
    db.commit()
    return {"session_id": session.id, "question_count": len(links), "paper_name": paper.name}


@router.get("/questions", response_model=dict)
def questions(
    keyword: str = "",
    difficulty: str = "",
    region: str = "",
    school: str = "",
    topic: str = "",
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    rows = _zsb_rows(db)
    if difficulty:
        rows = [q for q in rows if q.difficulty == difficulty]
    if region:
        rows = [q for q in rows if region in (q.tags_json or "")]
    if school:
        rows = [q for q in rows if school in (q.tags_json or "")]
    if topic:
        rows = [q for q in rows if topic in (q.tags_json or "")]
    if keyword:
        kw = keyword.lower()
        rows = [q for q in rows if kw in q.question_content.lower() or kw in (q.question_id or "").lower()]
    rows.sort(key=lambda q: q.question_id)
    total = len(rows)
    start = (page - 1) * size
    return {
        "total": total,
        "page": page,
        "size": size,
        "items": [_question_brief(q, with_answer=True) for q in rows[start:start + size]],
    }


@router.get("/checkin", response_model=dict)
def checkin_status(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    mine = db.query(models.ZsbCheckin).filter(models.ZsbCheckin.user_id == user.id).all()
    dates = {r.checkin_date for r in mine}
    return {
        "checked_today": _today() in dates,
        "streak": _streak(dates),
        "total_checkins": len(mine),
        "exp_gained": sum(r.exp_gained or 0 for r in mine),
        "history": sorted(dates),
    }


@router.post("/checkin", response_model=dict)
def checkin(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    today = _today()
    exists = db.query(models.ZsbCheckin).filter(
        models.ZsbCheckin.user_id == user.id,
        models.ZsbCheckin.checkin_date == today,
    ).first()
    if exists:
        raise HTTPException(status_code=400, detail="今天已经打过卡啦，明天再来")
    row = models.ZsbCheckin(user_id=user.id, checkin_date=today, exp_gained=10)
    db.add(row)
    user.exp = (user.exp or 0) + 10
    db.commit()
    mine = db.query(models.ZsbCheckin).filter(models.ZsbCheckin.user_id == user.id).all()
    return {
        "checked_today": True,
        "streak": _streak({r.checkin_date for r in mine}),
        "total_checkins": len(mine),
        "exp_gained": 10,
    }
