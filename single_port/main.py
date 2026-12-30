# -*- coding: utf-8 -*-
"""C Learning OS 单端口服务：FastAPI API + 已构建前端 + 随包 SQLite 数据库。

启动后会：
1. 用 seed.db 初始化 data/app.db；
2. 发布新种子库时（指纹变化）**保留原有用户账号与个人学习数据**，只刷新题库、
   试卷、章节等公共内容，避免每次发布把注册用户清空导致「注册完登录不上」；
3. 挂载 /assets 静态资源，其余路径回退到 index.html（支持前端路由刷新）。

用法：
    python main.py            # 默认 8000 端口
    PORT=8080 python main.py
"""
import hashlib
import os
import shutil
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)
DB = DATA / "app.db"
SEED = BASE / "seed.db"
SEED_SIG = DATA / ".seed-sig"


def _seed_signature(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ---------------------------------------------------------------- 用户数据保留
# 这些表属于「用户资产」，换题库时不能丢：账号、学习进度、练习/考试记录、收藏错题。
USER_TABLES = [
    "users",
    "learning_records",
    "practice_sessions",
    "practice_answers",
    "exam_sessions",
    "exam_answers",
    "wrong_questions",
    "favorites",
    "user_progress",
    "user_achievements",
    "user_daily_tasks",
    "zsb_checkins",
]

# 依赖公共内容主键的表：保留前先过滤掉指向已不存在的题目/试卷/知识点的行
_REQUIRES = {
    "practice_answers": [("question_id", "questions")],
    "exam_answers": [("question_id", "questions")],
    "wrong_questions": [("question_id", "questions")],
    "learning_records": [("kp_id", "knowledge_points")],
    "exam_sessions": [("paper_id", "exam_papers")],
    "user_progress": [("kp_id", "knowledge_points")],
}


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    row = conn.execute(
        "select 1 from sqlite_master where type='table' and name=?", (name,)
    ).fetchone()
    return bool(row)


def _columns(conn: sqlite3.Connection, name: str) -> list[str]:
    return [r[1] for r in conn.execute(f'PRAGMA table_info("{name}")')]


def _dump_user_data(path: Path) -> dict[str, list[dict]]:
    """把旧库里的用户数据读成 python 结构（表不存在或读失败就跳过）。"""
    snapshot: dict[str, list[dict]] = {}
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        for table in USER_TABLES:
            if not _table_exists(conn, table):
                continue
            try:
                rows = [dict(r) for r in conn.execute(f'select * from "{table}"')]
            except sqlite3.DatabaseError:
                continue
            snapshot[table] = rows
    finally:
        conn.close()
    return snapshot


def _restore_user_data(path: Path, snapshot: dict[str, list[dict]]) -> tuple[int, int]:
    """把快照写回新库；保留账号与会话，丢弃指向已删除题目/试卷的明细行。"""
    kept = dropped = 0
    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA foreign_keys=OFF")
        ids = {}
        for ref_table in {t for pairs in _REQUIRES.values() for _, t in pairs}:
            if _table_exists(conn, ref_table):
                ids[ref_table] = {r[0] for r in conn.execute(f'select id from "{ref_table}"')}
        for table, rows in snapshot.items():
            if not rows or not _table_exists(conn, table):
                continue
            target_cols = set(_columns(conn, table))
            refs = _REQUIRES.get(table, [])
            for row in rows:
                if any(
                    row.get(col) is not None
                    and ref_table in ids
                    and row.get(col) not in ids[ref_table]
                    for col, ref_table in refs
                ):
                    dropped += 1
                    continue
                use = [c for c in row if c in target_cols]
                if not use:
                    continue
                cols_sql = ",".join('"' + c + '"' for c in use)
                marks_sql = ",".join("?" for _ in use)
                sql = f'INSERT OR IGNORE INTO "{table}" ({cols_sql}) VALUES ({marks_sql})'
                cur = conn.execute(sql, [row[c] for c in use])
                if cur.rowcount:
                    kept += 1
        conn.commit()
    finally:
        conn.close()
    return kept, dropped


def _reset_db_with_user_data(snapshot: dict[str, list[dict]] | None) -> None:
    for suffix in ("-wal", "-shm"):
        sidecar = DB.with_name(DB.name + suffix)
        if sidecar.exists():
            sidecar.unlink()
    shutil.copyfile(SEED, DB)
    if not snapshot:
        return
    try:
        kept, dropped = _restore_user_data(DB, snapshot)
        print(f"[seed] 题库已更新，保留用户数据 {kept} 行，丢弃失效明细 {dropped} 行", flush=True)
    except Exception as exc:  # 迁移失败也不能让服务起不来，宁可只丢历史记录
        print(f"[seed] 用户数据迁移失败（已继续启动）：{exc}", flush=True)


if SEED.exists():
    signature = _seed_signature(SEED)
    previous = SEED_SIG.read_text(encoding="utf-8").strip() if SEED_SIG.exists() else ""
    if not DB.exists() or previous != signature:
        snapshot = None
        if DB.exists():
            try:
                snapshot = _dump_user_data(DB)
            except Exception as exc:
                print(f"[seed] 旧库读取失败，跳过用户数据迁移：{exc}", flush=True)
        _reset_db_with_user_data(snapshot)
        SEED_SIG.write_text(signature, encoding="utf-8")

os.environ.setdefault("DATABASE_URL", f"sqlite:///{DB.as_posix()}")

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from sqlalchemy import event  # noqa: E402

from app.config import settings  # noqa: E402
from app.database import Base, engine  # noqa: E402
from app.migrate_identity import ensure_identity_schema  # noqa: E402
from app.routers import ai, auth, exams, game, leaderboard, learning, practice, questions, zsb  # noqa: E402

if settings.database_url.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def _sqlite_pragma(dbapi_conn, _record):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA busy_timeout=15000")
        cur.close()


app = FastAPI(title="C Learning OS", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

for module in (auth, learning, practice, exams, game, ai, questions, zsb, leaderboard):
    app.include_router(module.router)


@app.on_event("startup")
def _startup():
    Base.metadata.create_all(bind=engine)
    ensure_identity_schema(engine)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "C Learning OS", "db": "sqlite"}


STATIC = BASE / "static"
if (STATIC / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")

# HTML 入口禁止缓存，避免重新发布后浏览器/网关仍加载旧版 index.html 与旧 JS 包
NO_CACHE_HEADERS = {
    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
    "Pragma": "no-cache",
    "Expires": "0",
}


def _index_html() -> FileResponse:
    """给 index.html 的静态资源引用追加构建版本参数，进一步规避历史缓存。"""
    index_path = STATIC / "index.html"
    assets_dir = STATIC / "assets"
    stamp = "0"
    if assets_dir.is_dir():
        js_files = list(assets_dir.glob("*.js"))
        if js_files:
            stamp = max(f.stat().st_mtime_ns for f in js_files)
    raw = index_path.read_text(encoding="utf-8")
    import re as _re
    raw = _re.sub(
        r'(/(?:assets|brand)/[^"\']+?)(?=["\'])',
        lambda m: f"{m.group(1)}{'&' if '?' in m.group(1) else '?'}v={stamp}",
        raw,
    )
    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=raw, headers=NO_CACHE_HEADERS)


@app.get("/{full_path:path}")
def spa(full_path: str):
    if full_path.startswith("api/"):
        return JSONResponse({"detail": "Not Found"}, status_code=404)
    if full_path:
        target = (STATIC / full_path).resolve()
        if str(target).startswith(str(STATIC.resolve())) and target.is_file():
            return FileResponse(target, headers=NO_CACHE_HEADERS if target.suffix in (".html", ".json") else None)
    return _index_html()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
