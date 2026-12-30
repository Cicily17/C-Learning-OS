# -*- coding: utf-8 -*-
"""专升本专栏：专项题库、历年试卷、每日打卡、专项练习/考试入口。"""
import json
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import attempt_service, game_service, models, question_banks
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


def _question_brief(q: models.Question, with_answer: bool = False, attempt: dict | None = None) -> dict:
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
        "attempt": attempt or dict(attempt_service.EMPTY_ATTEMPT),
    }
    if with_answer:
        data["correct_answer"] = q.correct_answer
        data["explanation"] = q.explanation or ""
    return data


def _paper_out(paper: models.ExamPaper, attempts: int = 0, paper_stat: dict | None = None) -> dict:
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
        "last_accuracy": paper_stat.get("last_accuracy") if paper_stat else None,
        "last_at": paper_stat.get("last_at") if paper_stat else None,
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
    zsb_rows = _zsb_rows(db)
    total = len(zsb_rows)
    bj_rows = [q for q in zsb_rows if "北京" in (q.tags_json or "")]
    papers = db.query(models.ExamPaper).filter(models.ExamPaper.config_json.like(f"%{BANK}%")).all()
    mine = db.query(models.ZsbCheckin).filter(models.ZsbCheckin.user_id == user.id).all()
    dates = {r.checkin_date for r in mine}
    exp = sum(r.exp_gained or 0 for r in mine)
    textbook_rows = (
        db.query(models.Question)
        .filter(
            models.Question.status == "active",
            (models.Question.tags_json.like("%教材同步%")) | (models.Question.tags_json.like("%谭浩强第5版%")),
        )
        .all()
    )
    all_qids = list({*(q.id for q in zsb_rows), *(q.id for q in textbook_rows)})
    q_attempts = attempt_service.user_question_attempts(db, user.id, all_qids)
    p_attempts = attempt_service.user_paper_attempts(db, user.id)

    practiced_zsb_count = sum(1 for q in zsb_rows if q_attempts.get(q.id, {}).get("attempted"))
    correct_zsb_count = sum(1 for q in zsb_rows if q_attempts.get(q.id, {}).get("last_is_correct") is True)
    practiced_bj_count = sum(1 for q in bj_rows if q_attempts.get(q.id, {}).get("attempted"))
    practiced_textbook_count = sum(1 for q in textbook_rows if q_attempts.get(q.id, {}).get("attempted"))
    practiced_paper_count = sum(1 for p in papers if (p_attempts.get(p.id, {}).get("attempts") or 0) > 0)

    return {
        "bank": BANK,
        "question_count": total,
        "paper_count": len(papers),
        "bj_question_count": len(bj_rows),
        "bj_paper_count": sum(1 for p in papers if '"region": "北京"' in (p.config_json or "")),
        "textbook_count": len(textbook_rows),
        "practiced_zsb_count": practiced_zsb_count,
        "correct_zsb_count": correct_zsb_count,
        "practiced_bj_count": practiced_bj_count,
        "practiced_textbook_count": practiced_textbook_count,
        "practiced_paper_count": practiced_paper_count,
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
    p_attempts = attempt_service.user_paper_attempts(db, user.id)
    items = [
        _paper_out(p, (p_attempts.get(p.id) or {}).get("attempts", 0), p_attempts.get(p.id))
        for p in rows
    ]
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
    q_ids = [link.question_id for link in links]
    q_attempts = attempt_service.user_question_attempts(db, user.id, q_ids)
    p_stat = attempt_service.user_paper_attempts(db, user.id).get(paper_id)
    qs = []
    for link in links:
        q = db.query(models.Question).filter(models.Question.id == link.question_id).first()
        if q:
            item = _question_brief(q, with_answer=True, attempt=attempt_service.format_attempt(q_attempts, q.id))
            item["paper_score"] = link.score
            qs.append(item)
    return {"paper": _paper_out(paper, (p_stat or {}).get("attempts", 0), p_stat), "questions": qs}


class OnlinePaperSubmitIn(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)
    duration_seconds: int = Field(default=0, ge=0, le=36000)


@router.post("/papers/{paper_id}/submit-online", response_model=dict)
def submit_online_paper(
    paper_id: str,
    payload: OnlinePaperSubmitIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """提交真题卷在线作答并持久化到个人练习记录、错题本与档案统计。"""
    paper = db.query(models.ExamPaper).filter(models.ExamPaper.id == paper_id).first()
    if not paper or BANK not in (paper.config_json or ""):
        raise HTTPException(status_code=404, detail="试卷不存在")
    links = db.query(models.ExamQuestion).filter(models.ExamQuestion.paper_id == paper_id).order_by(
        models.ExamQuestion.sort_order
    ).all()
    if not links:
        raise HTTPException(status_code=409, detail="该试卷暂无题目")

    now = datetime.now(timezone.utc)
    q_map = {
        q.id: q
        for q in db.query(models.Question).filter(models.Question.id.in_([l.question_id for l in links])).all()
    }
    ordered_qs = [q_map[l.question_id] for l in links if l.question_id in q_map]
    total = len(ordered_qs)
    config = {
        "bank": BANK,
        "source": "zsb_online_paper",
        "paper_id": paper_id,
        "paper_name": paper.name,
        "count": total,
    }
    session = models.PracticeSession(
        user_id=user.id,
        config_json=json.dumps(config, ensure_ascii=False),
        status="submitted",
        started_at=now,
        submitted_at=now,
        total_count=total,
        correct_count=0,
        accuracy=0.0,
    )
    db.add(session)
    db.flush()

    correct_count = 0
    answered_count = 0
    results: dict[str, dict] = {}
    for q in ordered_qs:
        raw_ans = (payload.answers.get(q.id) or "").strip()
        if raw_ans:
            answered_count += 1
            ok = attempt_service.is_answer_correct(q, raw_ans)
            if ok:
                correct_count += 1
                existing_wq = db.query(models.WrongQuestion).filter(
                    models.WrongQuestion.user_id == user.id,
                    models.WrongQuestion.question_id == q.id,
                ).first()
                if existing_wq and not existing_wq.mastered:
                    existing_wq.mastered = True
                    existing_wq.mastered_at = now
            else:
                wq = db.query(models.WrongQuestion).filter(
                    models.WrongQuestion.user_id == user.id,
                    models.WrongQuestion.question_id == q.id,
                ).first()
                if wq:
                    wq.wrong_count = (wq.wrong_count or 0) + 1
                    wq.last_wrong_at = now
                    wq.mastered = False
                    wq.mastered_at = None
                else:
                    db.add(models.WrongQuestion(
                        user_id=user.id,
                        question_id=q.id,
                        source="zsb_paper",
                        wrong_count=1,
                        last_wrong_at=now,
                    ))
            ans_is_correct: bool | None = ok
        else:
            ok = False
            ans_is_correct = None

        db.add(models.PracticeAnswer(
            session_id=session.id,
            question_id=q.id,
            user_answer=raw_ans,
            is_correct=ans_is_correct,
            attempted_at=now,
        ))
        results[q.id] = {
            "user_answer": raw_ans,
            "is_correct": ans_is_correct,
            "correct_answer": q.correct_answer,
            "explanation": q.explanation or "",
        }

    accuracy = correct_count / total if total else 0.0
    exp_gained = correct_count * 5
    dur = max(0, int(payload.duration_seconds or 0))
    session.correct_count = correct_count
    session.accuracy = accuracy
    user.exp = (user.exp or 0) + exp_gained
    user.total_study_seconds = (user.total_study_seconds or 0) + dur

    db.add(models.LearningRecord(
        user_id=user.id,
        record_type="practice",
        ref_id=session.id,
        duration_seconds=dur,
        detail_json=json.dumps({
            "source": "zsb_online_paper",
            "paper_id": paper_id,
            "paper_name": paper.name,
            "total": total,
            "answered": answered_count,
            "correct": correct_count,
            "accuracy": round(accuracy, 4),
            "duration_seconds": dur,
        }, ensure_ascii=False),
    ))
    unlocked = game_service.sync_after_practice(db, user, session)
    db.commit()
    return {
        "session_id": session.id,
        "paper_id": paper_id,
        "paper_name": paper.name,
        "total_count": total,
        "answered_count": answered_count,
        "correct_count": correct_count,
        "accuracy": round(accuracy, 4),
        "exp_gained": exp_gained,
        "unlocked": unlocked,
        "results": results,
    }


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
    status: str = "",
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

    q_attempts = attempt_service.user_question_attempts(db, user.id, [q.id for q in rows])
    attempted_count = sum(1 for q in rows if q_attempts.get(q.id, {}).get("attempted"))
    if status == "unattempted":
        rows = [q for q in rows if not q_attempts.get(q.id, {}).get("attempted")]
    elif status == "attempted":
        rows = [q for q in rows if q_attempts.get(q.id, {}).get("attempted")]
    elif status == "wrong":
        rows = [q for q in rows if q_attempts.get(q.id, {}).get("last_is_correct") is False]

    rows.sort(key=lambda q: q.question_id)
    total = len(rows)
    start = (page - 1) * size
    return {
        "total": total,
        "attempted_count": attempted_count,
        "page": page,
        "size": size,
        "items": [
            _question_brief(q, with_answer=True, attempt=attempt_service.format_attempt(q_attempts, q.id))
            for q in rows[start:start + size]
        ],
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
