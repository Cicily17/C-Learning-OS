# -*- coding: utf-8 -*-
"""题库分类：LeetCode / 专升本 / 本科 / 考研（互斥单库归属）。

每道题只归属一个题库，保证「选哪个题库就只出哪个题库的题」。
组卷题量不足时自动补题、AI 出题、自编题若显式指定题库，
则强制只归入该题库，不再叠加其他题库标签。
"""
import json

BANKS = [
    {"key": "leetcode", "name": "LeetCode 题库", "desc": "官方编程与算法实战题"},
    {"key": "专升本", "name": "专升本题库", "desc": "基础概念与语法"},
    {"key": "本科", "name": "本科题库", "desc": "课程同步练习"},
    {"key": "考研", "name": "考研题库", "desc": "综合与拔高题"},
    {"key": "ai", "name": "AI 题库", "desc": "按你的条件实时生成题目"},
]
BANK_KEYS = [b["key"] for b in BANKS]

CODE_TYPES = {"编程题", "找错题", "代码补全题", "程序结果分析题", "程序阅读题"}

# 来源标签 → 题库（按优先级匹配，先命中先归属，保证互斥）
_SOURCE_RULES = [
    ("考研", {"考研", "考研考试"}),
    ("专升本", {
        "专升本", "专升本考试", "北京", "依据考纲编制", "往年真题整理",
        "全国通用", "全国", "概念识别",
        "北方工业大学", "北京联合大学", "北京石油化工学院",
    }),
    ("leetcode", {"LeetCode", "官方真题"}),
]


def parse_bank_list(value) -> list[str]:
    """把 JSON 字符串或列表统一解析为字符串列表。"""
    if isinstance(value, list):
        return [str(x) for x in value]
    if isinstance(value, str):
        try:
            parsed = json.loads(value or "[]")
            return [str(x) for x in parsed] if isinstance(parsed, list) else []
        except (ValueError, TypeError):
            return []
    return []


def assign_single_bank(question_type: str, difficulty: str, tags, banks=None) -> str:
    """按题目真实来源标签与难度归入唯一题库；忽略旧多标签 banks 以避免串库。"""
    tagset = set(parse_bank_list(tags))
    for key, keywords in _SOURCE_RULES:
        if tagset & keywords:
            return key
    if tagset & {"谭浩强第5版", "教材同步", "教材例题", "教材作业", "本科考试"}:
        return "本科"
    if difficulty == "困难":
        return "考研"
    return "本科"


def classify_banks(question_type: str, difficulty: str, tags) -> list[str]:
    """返回单元素列表（互斥单库），保持既有调用方接口兼容。"""
    return [assign_single_bank(question_type, difficulty, tags)]


def in_bank(banks_json: str, bank: str) -> bool:
    return bank in parse_bank_list(banks_json)
