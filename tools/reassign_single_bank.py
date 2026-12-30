# -*- coding: utf-8 -*-
"""把 questions.banks_json 重分为互斥单库归属（幂等）。

用法：
    python tools/reassign_single_bank.py path/to/seed.db
"""
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.question_banks import BANK_KEYS, assign_single_bank  # noqa: E402


def main() -> None:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "single-port" / "seed.db")
    conn = sqlite3.connect(target)
    rows = conn.execute(
        "select id, question_type, difficulty, tags_json, banks_json from questions"
    ).fetchall()
    counter: Counter = Counter()
    updates = []
    for qid, qtype, diff, tags_json, banks_json in rows:
        bank = assign_single_bank(qtype, diff, tags_json, banks_json)
        new_json = json.dumps([bank], ensure_ascii=False)
        counter[bank] += 1
        if new_json != banks_json:
            updates.append((new_json, qid))
    conn.executemany("update questions set banks_json=? where id=?", updates)
    conn.commit()
    conn.close()
    print(f"已重分 {len(updates)}/{len(rows)} 道题 → {target}")
    for key in BANK_KEYS:
        if counter[key]:
            print(f"  {key}: {counter[key]}")


if __name__ == "__main__":
    main()
