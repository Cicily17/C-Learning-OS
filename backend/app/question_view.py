"""题目对外展示时的字段清洗。

背景：专升本编程题在入库时把参考答案原样写进了 code_content，前端作答区
会把它当成「初始代码」渲染，导致答题区直接出现完整答案。这里统一做一层
保护——只要 code_content 与 correct_answer 相同，就按空代码下发，让作答区
回到干净的空白状态。
"""

from __future__ import annotations

import re

_WS = re.compile(r"\s+")

# 程序填空题需要展示带空位的代码；读程序写结果需要给出待阅读的程序。
# 这两类即使 code_content 与答案等价也不该清空（实际上正常数据不会相等）。
_KEEP_CODE_TYPES = {"程序填空", "代码补全题", "读程序写结果"}


def _norm(text: str | None) -> str:
    return _WS.sub("", text or "")


def safe_code_content(question) -> str:
    """返回可以下发给作答端的代码片段；若它其实就是答案，返回空串。"""
    code = getattr(question, "code_content", "") or ""
    if not code.strip():
        return ""
    qtype = getattr(question, "question_type", "") or ""
    if qtype in _KEEP_CODE_TYPES:
        return code
    answer = getattr(question, "correct_answer", "") or ""
    if answer.strip() and _norm(code) == _norm(answer):
        return ""
    # 编程题里即使不完全相同，只要正文就是一份完整可运行程序（含 main 与 return 0），
    # 也视为答案而非题干模板，避免变体写法泄露。
    if qtype == "编程题" and "intmain" in _norm(code) and _norm(code).endswith("}"):
        if _norm(answer) and _norm(code)[:120] == _norm(answer)[:120]:
            return ""
    return code
