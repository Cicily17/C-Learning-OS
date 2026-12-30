"""Shared per-user question and paper attempt aggregation helpers.

Aggregates both submitted/answered PracticeSessions and submitted ExamSessions
for a single user so ZSB, textbook practice, and personal archive views display
consistent attempt progress while never leaking in-progress exam keys.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Iterable

from sqlalchemy.orm import Session

from . import models


EMPTY_ATTEMPT = {
    "attempted": False,
    "attempt_count": 0,
    "correct_count": 0,
    "last_is_correct": None,
    "last_user_answer": "",
    "last_attempted_at": None,
}


def _to_utc_ts(dt: datetime | None) -> float:
    if not dt:
        return 0.0
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc).timestamp()
    return dt.timestamp()


def _to_iso(dt: datetime | None) -> str | None:
    if not dt:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc).isoformat()
    return dt.isoformat()


def normalize_answer_text(raw: str | None) -> str:
    return (raw or "").strip().upper()


def is_answer_correct(question: models.Question, user_answer: str | None) -> bool:
    """Compare a user answer against a Question's correct_answer."""
    ua = normalize_answer_text(user_answer)
    ca = normalize_answer_text(question.correct_answer)
    if not ua or not ca:
        return False
    if question.question_type in {"single_choice", "true_false", "fill_blank"}:
        if ua == ca:
            return True
        # Multiple acceptable blank variants separated by | or /
        if question.question_type == "fill_blank":
            alts = [a.strip().upper() for a in (question.correct_answer or "").replace("｜", "|").split("|") if a.strip()]
            return ua in alts or (user_answer or "").strip() in [
                a.strip() for a in (question.correct_answer or "").replace("｜", "|").split("|") if a.strip()
            ]
        return False
    if question.question_type == "multi_choice":
        ua_set = "".join(sorted(ch for ch in ua if ch.isalpha()))
        ca_set = "".join(sorted(ch for ch in ca if ch.isalpha()))
        return bool(ua_set) and ua_set == ca_set
    # Subjective / coding quick check
    return (user_answer or "").strip() == (question.correct_answer or "").strip()


def user_question_attempts(
    db: Session,
    user_id: str,
    question_ids: Iterable[str] | None = None,
) -> dict[str, dict]:
    """Return {question_id: attempt_summary} for the given user."""
    qids = list(dict.fromkeys(question_ids)) if question_ids is not None else None
    if qids is not None and not qids:
        return {}

    agg: dict[str, dict] = {}

    def _record(qid: str, is_correct: bool | None, user_answer: str | None, when: datetime | None) -> None:
        has_input = bool((user_answer or "").strip()) or is_correct is not None
        if not has_input:
            return
        entry = agg.setdefault(
            qid,
            {
                "attempted": True,
                "attempt_count": 0,
                "correct_count": 0,
                "last_is_correct": None,
                "last_user_answer": "",
                "last_attempted_at": None,
                "_last_ts": -1.0,
            },
        )
        entry["attempt_count"] += 1
        if is_correct is True:
            entry["correct_count"] += 1
        ts = _to_utc_ts(when)
        if ts >= entry["_last_ts"]:
            entry["_last_ts"] = ts
            entry["last_is_correct"] = is_correct
            entry["last_user_answer"] = (user_answer or "").strip()
            entry["last_attempted_at"] = _to_iso(when)

    p_query = (
        db.query(models.PracticeAnswer, models.PracticeSession.submitted_at)
        .join(models.PracticeSession, models.PracticeAnswer.session_id == models.PracticeSession.id)
        .filter(models.PracticeSession.user_id == user_id)
    )
    if qids is not None:
        p_query = p_query.filter(models.PracticeAnswer.question_id.in_(qids))
    for pa, submitted_at in p_query.all():
        when = pa.attempted_at or submitted_at
        _record(pa.question_id, pa.is_correct, pa.user_answer, when)

    # Only count submitted exams so in-progress exam answers never leak ground truth
    e_query = (
        db.query(models.ExamAnswer, models.ExamSession.submitted_at)
        .join(models.ExamSession, models.ExamAnswer.session_id == models.ExamSession.id)
        .filter(
            models.ExamSession.user_id == user_id,
            models.ExamSession.status == "submitted",
        )
    )
    if qids is not None:
        e_query = e_query.filter(models.ExamAnswer.question_id.in_(qids))
    for ea, submitted_at in e_query.all():
        when = ea.answered_at or submitted_at
        _record(ea.question_id, ea.is_correct, ea.user_answer, when)

    for item in agg.values():
        item.pop("_last_ts", None)
    return agg


def format_attempt(attempts_map: dict[str, dict], question_id: str) -> dict:
    return dict(attempts_map.get(question_id) or EMPTY_ATTEMPT)


def user_paper_attempts(db: Session, user_id: str) -> dict[str, dict]:
    """Aggregate both ExamSessions and ZSB paper PracticeSessions per paper_id."""
    stats: dict[str, dict] = {}

    def _update(paper_id: str, accuracy: float | None, when: datetime | None, submitted: bool) -> None:
        if not paper_id:
            return
        cur = stats.setdefault(
            paper_id,
            {
                "attempts": 0,
                "submitted_count": 0,
                "last_accuracy": None,
                "last_at": None,
                "_last_ts": -1.0,
            },
        )
        cur["attempts"] += 1
        if submitted:
            cur["submitted_count"] += 1
        ts = _to_utc_ts(when)
        if ts >= cur["_last_ts"]:
            cur["_last_ts"] = ts
            if accuracy is not None:
                cur["last_accuracy"] = round(float(accuracy), 4)
            cur["last_at"] = _to_iso(when)

    exam_rows = (
        db.query(models.ExamSession)
        .filter(models.ExamSession.user_id == user_id)
        .all()
    )
    for s in exam_rows:
        _update(
            s.paper_id,
            s.accuracy if s.status == "submitted" else None,
            s.submitted_at or s.started_at,
            s.status == "submitted",
        )

    practice_rows = (
        db.query(models.PracticeSession)
        .filter(
            models.PracticeSession.user_id == user_id,
            models.PracticeSession.config_json.like('%"paper_id"%'),
        )
        .all()
    )
    for s in practice_rows:
        try:
            cfg = json.loads(s.config_json or "{}")
        except Exception:
            cfg = {}
        pid = cfg.get("paper_id")
        if pid:
            _update(
                pid,
                s.accuracy if s.status == "submitted" else None,
                s.submitted_at or s.started_at,
                s.status == "submitted",
            )

    for item in stats.values():
        item.pop("_last_ts", None)
    return stats
