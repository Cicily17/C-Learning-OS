# -*- coding: utf-8 -*-
"""录入北京专升本公开官方参考样题（北方工业大学本科招生网，2021 公开）。

题目文本按公开样题整理并修正 OCR 符号；程序输出由 C 语言语义逐题人工核对。
答案均标注来源，避免与按考纲生成的模拟题混淆。

用法：
    .venv/Scripts/python.exe -m app.seed_zsb_official --db ../build/single-port/seed.db
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .config import settings
from .models import Base, Chapter, KnowledgePoint, Question

# (题型, 题干, code, options, answer, 解析, 章节名)
ITEMS = [
    ("填空题", "表达式 3*7%2+7%2*5 的值是 ____。", "", [], "6",
     "先算乘除取模：21%2=1，7%2=1，故 1+1*5=6。", "运算符与表达式"),
    ("填空题", "一个 C 语言程序总是从 ____ 函数开始执行。", "", [], "main",
     "C 程序执行入口是 main 函数。", "C程序基本结构"),
    ("填空题", "int a[]={1,2,3,4,5,6,7}; 数组第一维的元素个数是 ____。", "", [], "7",
     "初始化列表有 7 个元素，省略的长度由初始化项数确定为 7。", "数组"),
    ("填空题", "判断两个字符串 str1 和 str2 是否相等应使用的库函数是 ____。", "", [], "strcmp",
     "字符串内容比较用 strcmp，不能用 == 比较地址。", "字符串"),
    ("填空题", "C 语言动态内存分配常用的库函数是 ____（写函数名即可）。", "", [], "malloc",
     "malloc 在堆上分配内存，返回值需强制转换并检查是否为 NULL。", "内存与文件操作"),
    ("填空题", "取地址运算符是 ____，取内容（间接访问）运算符是 ____。", "", [], "&、*",
     "& 取变量地址，* 通过地址访问所指对象。", "指针"),
    ("填空题", "C 语言源文件的扩展名是 ____，可执行文件的扩展名通常是 ____。", "", [], ".c、.exe",
     "源程序保存为 .c，编译连接后生成可执行文件（Windows 下为 .exe）。", "C程序基本结构"),
    ("单项选择题", "在 C 语言中，数字 029 是一个（ ）。", "",
     ["A. 八进制数", "B. 十六进制数", "C. 十进制数", "D. 非法数"], "D",
     "八进制数码只能是 0~7，出现 9 非法。", "数据类型"),
    ("单项选择题", "已知 int n, i=1, j=2; 执行 n=i<j?i++:j++; 后 i 和 j 的值分别为（ ）。", "",
     ["A. 1,2", "B. 1,3", "C. 2,2", "D. 2,3"], "C",
     "1<2 为真，取 i++（先取值后自增），i 变为 2，j 不变。", "运算符与表达式"),
    ("单项选择题", "C 语言对嵌套 if 语句的规定是：else 总是和（ ）配对。", "",
     ["A. 之前最近的一个 if", "B. 第一个 if", "C. 最后一个 if", "D. 之前最近的尚未配对的 if"], "D",
     "else 遵循最近配对原则，且该 if 尚未与其他 else 配对。", "选择结构"),
    ("单项选择题", "语句 for(x=0,y=0;(y!=123)&&(x<4);x++) 将执行（ ）。", "",
     ["A. 无限循环", "B. 循环次数不定", "C. 4 次", "D. 3 次"], "C",
     "y 始终为 0，条件只由 x<4 决定，x=0,1,2,3 共 4 次。", "循环结构"),
    ("单项选择题", "定义 int i=1; 执行 while (i++<5); 后 i 的值是（ ）。", "",
     ["A. 3", "B. 4", "C. 5", "D. 6"], "D",
     "i=5 时比较为假但后置 ++ 仍执行，循环结束时 i=6。", "循环结构"),
    ("单项选择题", "调用 strlen(\"abcd\\0ef\\0g\") 的返回值为（ ）。", "",
     ["A. 4", "B. 5", "C. 8", "D. 9"], "A",
     "strlen 遇到第一个 '\\0' 停止，统计 abcd 共 4 个字符。", "字符串"),
    ("单项选择题", "C 语言中二维数组元素在内存中的存放顺序是（ ）。", "",
     ["A. 按行存放", "B. 按列存放", "C. 用户自定义", "D. 编译器决定"], "A",
     "C 的二维数组按行优先连续存放。", "数组"),
    ("单项选择题", "有数组 int num[5]={10,20,30,40,50}; 则 num[3] 的值为（ ）。", "",
     ["A. 10", "B. 20", "C. 30", "D. 40"], "D",
     "下标从 0 开始，num[3] 是第 4 个元素 40。", "数组"),
    ("单项选择题", "char array[]=\"china\"; 数组 array 占用的内存空间为（ ）字节。", "",
     ["A. 4", "B. 5", "C. 6", "D. 7"], "C",
     "5 个字符加字符串结束标志 '\\0'，共 6 字节。", "字符串"),
    ("单项选择题", "C 语言中引用数组元素时，下标的数据类型允许是（ ）。", "",
     ["A. 只允许整型常量", "B. 整型变量", "C. 整型常量或整型表达式", "D. 任何类型的表达式"], "C",
     "下标必须是整型常量、变量或整型表达式。", "数组"),
    ("单项选择题", "已知 int *p,a; 则语句 p=&a; 中 & 的含义是（ ）。", "",
     ["A. 位运算符", "B. 逻辑运算符", "C. 取指针内容", "D. 取变量地址"], "D",
     "一元 & 是取地址运算符。", "指针"),
    ("填空题", "阅读程序，写出输出结果。",
     "#include <stdio.h>\n"
     "int main(void) {\n"
     "    int a = -1, b = 4, k;\n"
     "    k = (++a < 0) && !(b-- < 0);\n"
     "    printf(\"%d,%d,%d\\n\", k, a, b);\n"
     "    return 0;\n"
     "}", [], "0,0,4",
     "++a 后 a=0，0<0 为假，&& 短路，b-- 不执行，b 仍为 4，k=0。", "运算符与表达式"),
    ("填空题", "阅读程序，写出输出结果。",
     "#include <stdio.h>\n"
     "int main(void) {\n"
     "    int a=3, b=2, c=1;\n"
     "    int x=10, y=20;\n"
     "    if (a < b)\n"
     "        if (b != 0)\n"
     "            if (!x) y = 1;\n"
     "            else if (x) y = 0;\n"
     "    y = -1;\n"
     "    printf(\"%d\", y);\n"
     "    return 0;\n"
     "}", [], "-1",
     "a<b 为假，整段嵌套 if 被跳过，随后 y=-1 覆盖原值。", "选择结构"),
    ("填空题", "阅读程序，写出输出结果（字符之间不要加空格）。",
     "#include <stdio.h>\n"
     "int main(void) {\n"
     "    int i, x[3][3] = {1,2,3,4,5,6,7,8,9};\n"
     "    for (i = 0; i < 3; i++)\n"
     "        printf(\"%d\", x[i][2-i]);\n"
     "    return 0;\n"
     "}", [], "357",
     "依次输出 x[0][2]=3、x[1][1]=5、x[2][0]=7。", "数组"),
    ("填空题", "阅读程序，写出输出结果（用逗号分隔）。",
     "#include <stdio.h>\n"
     "void fun(int a, int b, int c) { a=456; b=567; c=678; }\n"
     "int main(void) {\n"
     "    int x=10, y=20, z=30;\n"
     "    fun(x, y, z);\n"
     "    printf(\"%d,%d,%d\", z, y, x);\n"
     "    return 0;\n"
     "}", [], "30,20,10",
     "参数为值传递，fun 中修改形参不影响实参，主函数变量不变。", "函数"),
    ("填空题", "阅读程序，写出输出结果（字符之间不要加空格）。",
     "#include <stdio.h>\n"
     "int main(void) {\n"
     "    char *p = \"happy new year\";\n"
     "    char *q = p;\n"
     "    int k;\n"
     "    for (k = 1; k < 8; k++) { putchar(*q); q++; }\n"
     "    return 0;\n"
     "}", [], "happy n",
     "循环 7 次，依次输出字符串前 7 个字符：h a p p y 空格 n。", "指针"),
]


def seed(url: str) -> int:
    engine = create_engine(url)
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    chapters = {c.name: c.id for c in db.query(Chapter).all()}
    kps = {kp.chapter_id: kp.id for kp in db.query(KnowledgePoint).all()}
    fallback = next(iter(chapters.values()))
    made = 0
    try:
        for idx, (qtype, content, code, opts, answer, expl, topic) in enumerate(ITEMS, start=1):
            qid = f"BJOF{idx:04d}"
            if db.query(Question).filter(Question.question_id == qid).first():
                continue
            cid = next((v for k, v in chapters.items() if k in topic), fallback)
            options = [{"key": chr(65 + i), "text": o[3:]} for i, o in enumerate(opts)]
            tags = ["专升本", "北京", "北方工业大学", "官方参考样题", topic]
            db.add(Question(
                id=str(uuid4()), question_id=qid, chapter_id=cid,
                knowledge_point_id=kps.get(cid, fallback),
                question_type=qtype, difficulty="简单", question_content=content,
                code_content=code, options_json=json.dumps(options, ensure_ascii=False),
                correct_answer=answer, explanation=expl,
                tags_json=json.dumps(tags, ensure_ascii=False),
                banks_json=json.dumps(["专升本", "专升本强化"], ensure_ascii=False),
                source_type="preset", status="active", created_at=datetime.utcnow(),
            ))
            made += 1
        db.commit()
        return made
    finally:
        db.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="SQLite 路径")
    args = ap.parse_args()
    url = f"sqlite:///{args.db}" if args.db else settings.database_url
    print(f"官方参考样题新增 {seed(url)} 道")


if __name__ == "__main__":
    main()
