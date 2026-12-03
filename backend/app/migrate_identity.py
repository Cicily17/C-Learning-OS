# -*- coding: utf-8 -*-
"""轻量迁移：给存量库补校园身份字段与专升本打卡表。幂等，SQLite/PostgreSQL 通用。"""
from sqlalchemy import inspect, text


def ensure_identity_schema(engine) -> None:
    insp = inspect(engine)
    cols = {c["name"] for c in insp.get_columns("users")} if insp.has_table("users") else set()
    additions = {
        "real_name": "VARCHAR(64)",
        "student_id": "VARCHAR(64)",
        "school": "VARCHAR(128)",
        "major": "VARCHAR(128)",
        "class_name": "VARCHAR(128)",
    }
    with engine.begin() as conn:
        for name, typ in additions.items():
            if name not in cols:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {name} {typ}"))
        if not insp.has_table("zsb_checkins"):
            conn.execute(text(
                "CREATE TABLE zsb_checkins ("
                "id VARCHAR(36) PRIMARY KEY, user_id VARCHAR(36) NOT NULL, "
                "checkin_date VARCHAR(10) NOT NULL, exp_gained INTEGER DEFAULT 10, "
                "created_at DATETIME)"
            ))
            conn.execute(text(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_zsb_checkin "
                "ON zsb_checkins (user_id, checkin_date)"
            ))
