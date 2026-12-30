import json
import random
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from .. import attempt_service, models, schemas
from ..auth import get_current_user
from ..database import get_db
from ..question_view import safe_code_content
from ..textbook_tan5_data import (
    BOOK_CHAPTERS,
    BOOK_TAG,
    BOOK_TITLE,
    EXAMPLE_TAG,
    HOMEWORK_TAG,
    SYNC_TAG,
)

router = APIRouter(prefix="/api/learning", tags=["learning"])


def _kp_textbook_meta(db: Session, kp_id: Optional[str] = None) -> dict[str, dict]:
    """统计每个知识点对应的教材例题/作业数量与例题标题（单次遍历，避免 N+1 查询）。"""
    meta: dict[str, dict] = {}
    for q, _tags, item_kind, _bchap, title in _textbook_rows(db):
        if kp_id and q.knowledge_point_id != kp_id:
            continue
        bucket = meta.setdefault(
            q.knowledge_point_id,
            {"example_count": 0, "homework_count": 0, "example_titles": []},
        )
        if item_kind == "example":
            bucket["example_count"] += 1
            if title not in bucket["example_titles"]:
                bucket["example_titles"].append(title)
        else:
            bucket["homework_count"] += 1
    return meta


def _kp_out(
    db: Session,
    kp: models.KnowledgePoint,
    user: models.User,
    tb_meta: Optional[dict] = None,
) -> schemas.KnowledgePointOut:
    progress = (
        db.query(models.UserProgress)
        .filter(models.UserProgress.user_id == user.id, models.UserProgress.kp_id == kp.id)
        .first()
    )
    fav = (
        db.query(models.Favorite)
        .filter(
            models.Favorite.user_id == user.id,
            models.Favorite.target_type == "knowledge_point",
            models.Favorite.target_id == kp.id,
        )
        .first()
    )
    data = schemas.KnowledgePointOut.model_validate(kp)
    if progress:
        data.progress_status = progress.status
        data.progress_pct = progress.progress_pct or 0
        data.mastered = progress.status == "mastered"
    data.favorited = fav is not None
    if tb_meta:
        data.textbook_example_count = tb_meta["example_count"]
        data.textbook_homework_count = tb_meta["homework_count"]
        data.textbook_example_titles = tb_meta["example_titles"]
    return data


@router.get("/chapters", response_model=list[schemas.ChapterOut])
def list_chapters(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    chapters = db.query(models.Chapter).order_by(models.Chapter.order_index).all()
    result = []
    for ch in chapters:
        count = db.query(models.KnowledgePoint).filter(models.KnowledgePoint.chapter_id == ch.id).count()
        item = schemas.ChapterOut.model_validate(ch)
        item.kp_count = count
        result.append(item)
    return result


@router.get("/knowledge-points", response_model=list[schemas.KnowledgePointOut])
def list_kps(
    chapter_id: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    query = (
        db.query(models.KnowledgePoint)
        .join(models.Chapter, models.Chapter.id == models.KnowledgePoint.chapter_id)
        .filter(models.KnowledgePoint.is_active.is_(True))
    )
    if chapter_id:
        query = query.filter(models.KnowledgePoint.chapter_id == chapter_id)
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            (models.KnowledgePoint.name.like(like))
            | (models.KnowledgePoint.summary.like(like))
            | (models.KnowledgePoint.code.like(like))
        )
    kps = query.order_by(models.Chapter.order_index, models.KnowledgePoint.order_index).all()
    tb_map = _kp_textbook_meta(db)
    return [_kp_out(db, kp, user, tb_map.get(kp.id)) for kp in kps]


@router.get("/knowledge-points/{kp_id}", response_model=schemas.KnowledgePointOut)
def get_kp(kp_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    kp = db.query(models.KnowledgePoint).filter(models.KnowledgePoint.id == kp_id).first()
    if not kp:
        raise HTTPException(status_code=404, detail="知识点不存在")
    return _kp_out(db, kp, user, _kp_textbook_meta(db, kp_id=kp.id).get(kp.id))


@router.put("/knowledge-points/{kp_id}/progress", response_model=schemas.MessageOut)
def update_progress(
    kp_id: str,
    payload: schemas.KPProgressIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    kp = db.query(models.KnowledgePoint).filter(models.KnowledgePoint.id == kp_id).first()
    if not kp:
        raise HTTPException(status_code=404, detail="知识点不存在")

    progress = (
        db.query(models.UserProgress)
        .filter(models.UserProgress.user_id == user.id, models.UserProgress.kp_id == kp_id)
        .first()
    )
    if not progress:
        progress = models.UserProgress(user_id=user.id, kp_id=kp_id, chapter_id=kp.chapter_id)
        db.add(progress)

    if payload.status is not None:
        if payload.status not in ("locked", "available", "in_progress", "completed", "mastered"):
            raise HTTPException(status_code=400, detail="无效的状态值")
        progress.status = payload.status
        if payload.status in ("completed", "mastered"):
            progress.completed_at = datetime.now(timezone.utc)
        if payload.status == "mastered":
            progress.mastered_at = datetime.now(timezone.utc)
            user.exp += 10
    if payload.progress_pct is not None:
        progress.progress_pct = max(0, min(100, payload.progress_pct))
    if payload.mastered is True:
        progress.status = "mastered"
        progress.mastered_at = datetime.now(timezone.utc)
        user.exp += 10

    progress.last_studied_at = datetime.now(timezone.utc)

    existing = (
        db.query(models.LearningRecord)
        .filter(
            models.LearningRecord.user_id == user.id,
            models.LearningRecord.record_type == "kp_study",
            models.LearningRecord.ref_id == kp_id,
        )
        .first()
    )
    if not existing:
        db.add(models.LearningRecord(
            user_id=user.id, record_type="kp_study", ref_id=kp_id,
            chapter_id=kp.chapter_id, kp_id=kp_id, duration_seconds=kp.estimated_minutes * 60,
            detail_json=json.dumps({"name": kp.name}, ensure_ascii=False),
        ))

    db.commit()
    return schemas.MessageOut(message="学习进度已保存")


@router.post("/favorites", response_model=schemas.MessageOut)
def toggle_favorite(
    payload: schemas.FavoriteIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    fav = (
        db.query(models.Favorite)
        .filter(
            models.Favorite.user_id == user.id,
            models.Favorite.target_type == payload.target_type,
            models.Favorite.target_id == payload.target_id,
        )
        .first()
    )
    if fav:
        db.delete(fav)
        message = "已取消收藏"
    else:
        db.add(models.Favorite(
            user_id=user.id, target_type=payload.target_type, target_id=payload.target_id
        ))
        message = "已收藏"
    db.commit()
    return schemas.MessageOut(message=message)


@router.get("/favorites", response_model=list[dict])
def list_favorites(
    db: Session = Depends(get_db), user: models.User = Depends(get_current_user)
):
    rows = (
        db.query(models.Favorite)
        .filter(models.Favorite.user_id == user.id)
        .order_by(models.Favorite.created_at.desc())
        .all()
    )
    result = []
    for row in rows:
        title = ""
        if row.target_type == "knowledge_point":
            kp = db.query(models.KnowledgePoint).filter(models.KnowledgePoint.id == row.target_id).first()
            title = kp.name if kp else "已删除的知识点"
        elif row.target_type == "question":
            q = db.query(models.Question).filter(models.Question.id == row.target_id).first()
            title = q.question_content[:60] if q else "已删除的题目"
        result.append({
            "id": row.id, "target_type": row.target_type, "target_id": row.target_id,
            "title": title, "created_at": row.created_at.isoformat(),
        })
    return result


@router.get("/dashboard", response_model=schemas.DashboardOut)
def dashboard(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    practice_sessions = (
        db.query(models.PracticeSession)
        .filter(models.PracticeSession.user_id == user.id, models.PracticeSession.status == "submitted")
        .all()
    )
    exam_sessions = (
        db.query(models.ExamSession)
        .filter(models.ExamSession.user_id == user.id, models.ExamSession.status == "submitted")
        .all()
    )
    total_practice = len(practice_sessions)
    total_exam = len(exam_sessions)
    all_acc = [s.accuracy for s in practice_sessions + exam_sessions if s.accuracy is not None]
    avg_accuracy = sum(all_acc) / len(all_acc) if all_acc else 0.0

    wrong_count = (
        db.query(models.WrongQuestion)
        .filter(models.WrongQuestion.user_id == user.id, models.WrongQuestion.mastered.is_(False))
        .count()
    )
    total_kp = db.query(models.KnowledgePoint).filter(models.KnowledgePoint.is_active.is_(True)).count()
    studied_kp = (
        db.query(models.UserProgress)
        .filter(models.UserProgress.user_id == user.id, models.UserProgress.kp_id.isnot(None))
        .count()
    )
    mastery_rate = (studied_kp / total_kp * 100) if total_kp else 0.0

    records = (
        db.query(models.LearningRecord)
        .filter(models.LearningRecord.user_id == user.id)
        .order_by(models.LearningRecord.created_at.desc())
        .limit(8)
        .all()
    )
    recent = [{
        "id": r.id,
        "type": r.record_type,
        "ref_id": r.ref_id,
        "duration_seconds": r.duration_seconds or 0,
        "detail": r.detail_json,
        "created_at": r.created_at.isoformat(),
    } for r in records]

    trend = []
    for s in sorted(practice_sessions, key=lambda x: x.submitted_at or x.started_at)[-10:]:
        trend.append({
            "date": (s.submitted_at or s.started_at).strftime("%m-%d"),
            "value": round(s.accuracy * 100, 1),
            "type": "practice",
        })
    for s in sorted(exam_sessions, key=lambda x: x.submitted_at or x.started_at)[-10:]:
        trend.append({
            "date": (s.submitted_at or s.started_at).strftime("%m-%d"),
            "value": round(s.accuracy * 100, 1),
            "type": "exam",
        })
    trend = sorted(trend, key=lambda x: x["date"])[-12:]

    return schemas.DashboardOut(
        user=user, total_practice=total_practice, total_exam=total_exam,
        avg_accuracy=round(avg_accuracy, 4), wrong_count=wrong_count,
        studied_kp_count=studied_kp, total_kp_count=total_kp,
        mastery_rate=round(mastery_rate, 1), recent_records=recent, trend=trend,
    )


class TextbookPracticeIn(BaseModel):
    question_ids: list[str] = Field(default_factory=list)
    chapter_id: Optional[str] = None
    kp_id: Optional[str] = None
    kind: Optional[str] = None
    book_chapter: Optional[str] = None
    difficulty: Optional[str] = None
    question_type: Optional[str] = None
    keyword: Optional[str] = None
    count: Optional[int] = Field(default=None, ge=1, le=200)
    shuffle: bool = False
    time_limit_minutes: Optional[int] = Field(default=None, ge=1, le=180)
    title: Optional[str] = None


def _parse_tags(raw: Optional[str]) -> list[str]:
    try:
        vals = json.loads(raw or "[]")
        return [str(v) for v in vals] if isinstance(vals, list) else []
    except (ValueError, TypeError):
        return []


def _textbook_rows(db: Session) -> list[tuple[models.Question, list[str], str, str, str]]:
    """查询全部激活的教材同步题，返回 (Question, tags, kind, book_chapter, title)。"""
    rows = db.query(models.Question).filter(models.Question.status == "active").all()
    chapter_rank = {name: i for i, name in enumerate(BOOK_CHAPTERS)}
    picked = []
    for q in rows:
        tags = _parse_tags(q.tags_json)
        if SYNC_TAG not in tags and BOOK_TAG not in tags:
            continue
        kind = "example" if EXAMPLE_TAG in tags or q.question_id.startswith("TBEX") else "homework"
        book_chapter = next((t for t in tags if t in chapter_rank), tags[3] if len(tags) > 3 else "其他章节")
        title = tags[4] if len(tags) > 4 else q.question_content.splitlines()[0][:60]
        picked.append((q, tags, kind, book_chapter, title))
    picked.sort(key=lambda r: (
        chapter_rank.get(r[3], 999),
        0 if r[2] == "example" else 1,
        r[0].question_id,
    ))
    return picked


@router.get("/textbook/items", response_model=dict)
def list_textbook_items(
    chapter_id: Optional[str] = None,
    kp_id: Optional[str] = None,
    kind: Optional[str] = None,
    book_chapter: Optional[str] = None,
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    all_rows = _textbook_rows(db)
    ch_map = {c.id: c for c in db.query(models.Chapter).all()}
    kp_map = {k.id: k for k in db.query(models.KnowledgePoint).all()}
    attempts_map = attempt_service.user_question_attempts(db, user.id, [q.id for q, *_ in all_rows])

    # 教材章节目录计数始终基于全量教材同步题，便于侧栏展示各章数量与已刷进度
    chap_stats: dict[str, dict] = {
        name: {"name": name, "total": 0, "example_count": 0, "homework_count": 0, "attempted_count": 0}
        for name in BOOK_CHAPTERS
    }
    total_practiced_count = 0
    for q, _tags, item_kind, bchap, _title in all_rows:
        bucket = chap_stats.setdefault(
            bchap, {"name": bchap, "total": 0, "example_count": 0, "homework_count": 0, "attempted_count": 0}
        )
        bucket["total"] += 1
        if item_kind == "example":
            bucket["example_count"] += 1
        else:
            bucket["homework_count"] += 1
        if attempts_map.get(q.id, {}).get("attempted"):
            bucket["attempted_count"] += 1
            total_practiced_count += 1

    filtered = []
    kw = (keyword or "").strip().lower()
    for q, tags, item_kind, bchap, title in all_rows:
        if chapter_id and q.chapter_id != chapter_id:
            continue
        if kp_id and q.knowledge_point_id != kp_id:
            continue
        if kind in ("example", "homework") and item_kind != kind:
            continue
        if book_chapter and bchap != book_chapter:
            continue
        att = attempt_service.format_attempt(attempts_map, q.id)
        if status == "unattempted" and att["attempted"]:
            continue
        if status == "attempted" and not att["attempted"]:
            continue
        if status == "wrong" and att["last_is_correct"] is not False:
            continue
        if kw:
            ch = ch_map.get(q.chapter_id)
            kp = kp_map.get(q.knowledge_point_id)
            haystack = " ".join([
                q.question_id or "",
                title,
                bchap,
                q.question_content or "",
                ch.name if ch else "",
                kp.name if kp else "",
            ]).lower()
            if kw not in haystack:
                continue
        ch = ch_map.get(q.chapter_id)
        kp = kp_map.get(q.knowledge_point_id)
        filtered.append({
            "id": q.id,
            "question_id": q.question_id,
            "kind": item_kind,
            "kind_label": EXAMPLE_TAG if item_kind == "example" else HOMEWORK_TAG,
            "title": title,
            "book_chapter": bchap,
            "chapter_id": q.chapter_id,
            "chapter_code": ch.code if ch else "",
            "chapter_name": ch.name if ch else "",
            "knowledge_point_id": q.knowledge_point_id,
            "knowledge_point_code": kp.code if kp else "",
            "knowledge_point_name": kp.name if kp else "",
            "question_type": q.question_type,
            "difficulty": q.difficulty,
            "question_content": q.question_content,
            "code_content": safe_code_content(q),
            "correct_answer": q.correct_answer,
            "explanation": q.explanation or "",
            "options_json": q.options_json or "[]",
            "tags": tags,
            "score": q.score,
            "attempt": att,
        })

    ex_count = sum(1 for item in filtered if item["kind"] == "example")
    hw_count = len(filtered) - ex_count
    practiced_count = sum(1 for item in filtered if item["attempt"]["attempted"])
    return {
        "book": BOOK_TITLE,
        "total": len(filtered),
        "example_count": ex_count,
        "homework_count": hw_count,
        "practiced_count": practiced_count,
        "total_practiced_count": total_practiced_count,
        "total_all_count": len(all_rows),
        "book_chapters": [s for s in chap_stats.values() if s["total"] > 0],
        "items": filtered,
    }


def _filter_textbook_questions(db: Session, payload: TextbookPracticeIn) -> list[models.Question]:
    """根据指定 ID 或筛选条件解析教材同步题目列表。"""
    all_rows = _textbook_rows(db)
    if payload.question_ids:
        wanted = set(payload.question_ids)
        by_id = {q.id: q for q, *_ in all_rows}
        by_qid = {q.question_id: q for q, *_ in all_rows}
        picked: list[models.Question] = []
        seen: set[str] = set()
        for key in payload.question_ids:
            q = by_id.get(key) or by_qid.get(key)
            if q and q.id not in seen:
                picked.append(q)
                seen.add(q.id)
        if not picked:
            picked = [q for q, *_ in all_rows if q.id in wanted or q.question_id in wanted]
    else:
        ch_map = {c.id: c for c in db.query(models.Chapter).all()}
        kp_map = {k.id: k for k in db.query(models.KnowledgePoint).all()}
        kw = (payload.keyword or "").strip().lower()
        picked = []
        for q, _tags, item_kind, bchap, title in all_rows:
            if payload.chapter_id and q.chapter_id != payload.chapter_id:
                continue
            if payload.kp_id and q.knowledge_point_id != payload.kp_id:
                continue
            if payload.kind in ("example", "homework") and item_kind != payload.kind:
                continue
            if payload.book_chapter and bchap != payload.book_chapter:
                continue
            if payload.difficulty and q.difficulty != payload.difficulty:
                continue
            if payload.question_type and q.question_type != payload.question_type:
                continue
            if kw:
                ch = ch_map.get(q.chapter_id)
                kp = kp_map.get(q.knowledge_point_id)
                haystack = " ".join([
                    q.question_id or "",
                    title,
                    bchap,
                    q.question_content or "",
                    ch.name if ch else "",
                    kp.name if kp else "",
                ]).lower()
                if kw not in haystack:
                    continue
            picked.append(q)

    if not picked:
        raise HTTPException(status_code=409, detail="当前筛选条件下暂无教材题目")

    if payload.shuffle:
        random.shuffle(picked)
    if payload.count and payload.count < len(picked):
        picked = picked[:payload.count]
    return picked


@router.post("/textbook/practice", response_model=dict)
def start_textbook_practice(
    payload: TextbookPracticeIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """将筛选后的教材例题/作业直接转为一次真实练习会话。"""
    picked = _filter_textbook_questions(db, payload)
    session_title = payload.title or f"{BOOK_TITLE} · 同步练习"
    time_limit = payload.time_limit_minutes * 60 if payload.time_limit_minutes else None
    config = {
        "source": "textbook_tan5",
        "book": BOOK_TITLE,
        "title": session_title,
        "book_chapter": payload.book_chapter or "",
        "kind": payload.kind or "",
        "chapter_ids": [payload.chapter_id] if payload.chapter_id else [],
        "knowledge_point_ids": [payload.kp_id] if payload.kp_id else [],
        "difficulties": [payload.difficulty] if payload.difficulty else [],
        "question_types": [payload.question_type] if payload.question_type else [],
        "count": len(picked),
    }
    session = models.PracticeSession(
        user_id=user.id,
        config_json=json.dumps(config, ensure_ascii=False),
        total_count=len(picked),
        time_limit_seconds=time_limit,
    )
    db.add(session)
    db.flush()
    for q in picked:
        db.add(models.PracticeAnswer(session_id=session.id, question_id=q.id))
    db.commit()
    return {
        "session_id": session.id,
        "question_count": len(picked),
        "time_limit_seconds": time_limit,
        "title": session_title,
    }


@router.post("/textbook/exam", response_model=dict)
def start_textbook_exam(
    payload: TextbookPracticeIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """按筛选条件从教材例题/作业中组卷并开启一次服务端保密模拟考试。"""
    picked = _filter_textbook_questions(db, payload)
    duration = payload.time_limit_minutes or 45
    paper_name = payload.title or f"{BOOK_TITLE} · 专项模拟测验"
    scores = [q.score or 2 for q in picked]
    total_score = sum(scores)
    config = {
        "source": "textbook_tan5",
        "book": BOOK_TITLE,
        "book_chapter": payload.book_chapter or "",
        "kind": payload.kind or "",
        "duration_minutes": duration,
        "chapter_ids": [payload.chapter_id] if payload.chapter_id else [],
        "knowledge_point_ids": [payload.kp_id] if payload.kp_id else [],
        "difficulties": [payload.difficulty] if payload.difficulty else [],
        "question_types": [payload.question_type] if payload.question_type else [],
        "count": len(picked),
    }
    paper = models.ExamPaper(
        name=paper_name,
        config_json=json.dumps(config, ensure_ascii=False),
        type_score_json=json.dumps({}, ensure_ascii=False),
        total_score=total_score,
        question_count=len(picked),
        created_by=user.id,
    )
    db.add(paper)
    db.flush()
    for order, (q, sc) in enumerate(zip(picked, scores)):
        db.add(models.ExamQuestion(paper_id=paper.id, question_id=q.id, score=sc, sort_order=order))
        db.add(models.ExamAnswerKey(
            paper_id=paper.id,
            question_id=q.id,
            correct_answer=q.correct_answer,
            explanation=q.explanation or "",
        ))
    now = datetime.now(timezone.utc)
    session = models.ExamSession(
        user_id=user.id,
        paper_id=paper.id,
        deadline_at=now + timedelta(minutes=duration),
        total_score=total_score,
    )
    db.add(session)
    db.flush()
    for q in picked:
        db.add(models.ExamAnswer(session_id=session.id, question_id=q.id))
    db.commit()
    return {
        "session_id": session.id,
        "paper_id": paper.id,
        "paper_name": paper.name,
        "question_count": len(picked),
        "total_score": total_score,
        "duration_seconds": duration * 60,
    }
