# -*- coding: utf-8 -*-
"""谭浩强《C程序设计教程（第5版）》核心章节同步例题与课后作业数据。

说明：
- 依据教材第1~10章核心教学大纲原创编写，所有 C11 程序均经 gcc -std=c11 -Wall 校验。
- 关键例题（kind="example"）同步写入题库（questions）与对应知识点的逐行拆解示例（examples_json）；
- 课后作业（kind="homework"）同步写入题库（questions），并与知识课堂的「教材例题与作业」联动。
- 如需录入教材逐字原题，可使用 `python -m app.seed_textbook_tan5 --from-json <file>`。
"""
from __future__ import annotations

BOOK_TITLE = "谭浩强《C程序设计教程（第5版）》"
BOOK_TAG = "谭浩强第5版"
SYNC_TAG = "教材同步"
EXAMPLE_TAG = "教材例题"
HOMEWORK_TAG = "教材作业"

BOOK_CHAPTERS = [
    "第1~3章 顺序程序设计",
    "第4章 选择结构程序设计",
    "第5章 循环结构程序设计",
    "第6章 利用数组处理批量数据",
    "第7章 用函数实现模块化程序设计",
    "第8章 善于利用指针",
    "第9章 用户自己建立数据类型",
    "第10章 对文件的输入输出",
    "拓展专题：综合实战与进阶",
]

STARTER_C11 = (
    "#include <stdio.h>\n\n"
    "int main(void) {\n"
    "    /* 请在此编写你的 C11 程序 */\n"
    "    return 0;\n"
    "}\n"
)


def _opts(items: list[tuple[str, str]]) -> list[dict]:
    return [{"key": k, "text": v} for k, v in items]


TEXTBOOK_ITEMS: list[dict] = [
    # =========================================================================
    # 第1~3章 顺序程序设计
    # =========================================================================
    {
        "question_id": "TBEX0301",
        "kind": "example",
        "book_chapter": "第1~3章 顺序程序设计",
        "chapter_code": "CH02",
        "kp_code": "CH02-05",
        "title": "华氏温度转摄氏温度（浮点除法防截断）",
        "question_type": "编程题",
        "difficulty": "入门",
        "question_content": (
            "【教材同步关键例题 · 第3章 顺序程序设计】\n"
            "输入一个华氏温度 f（double 类型），按公式 c = 5/9 * (f - 32) 计算并输出对应的摄氏温度（保留 2 位小数）。\n"
            "要求避免整数除法 `5 / 9` 被截断为 0 的常见错误。\n\n"
            "输入示例：98.6\n输出示例：37.00"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    double f = 0.0, c = 0.0;\n"
            "    if (scanf(\"%lf\", &f) != 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    c = (5.0 / 9.0) * (f - 32.0);\n"
            "    printf(\"%.2f\\n\", c);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    double f = 98.6;\n"
            "    double c = (5.0 / 9.0) * (f - 32.0);\n"
            "    printf(\"华氏 %.1f 对应摄氏 %.2f\\n\", f, c);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "C 语言中 5/9 是整数除法结果为 0，必须写成 5.0/9.0 或 5.0/9 触发浮点运算；读取 double 使用 %lf，输出保留两位小数用 %.2f。",
        "score": 2,
        "extra_tags": ["顺序结构", "数据类型转换", "printf和scanf"],
    },
    {
        "question_id": "TBEX0302",
        "kind": "example",
        "book_chapter": "第1~3章 顺序程序设计",
        "chapter_code": "CH02",
        "kp_code": "CH02-03",
        "title": "大写字母转小写字母与 ASCII 码输出",
        "question_type": "编程题",
        "difficulty": "入门",
        "question_content": (
            "【教材同步关键例题 · 第3章 顺序程序设计】\n"
            "从键盘读入一个大写英文字母（如 'A'），将其转换为对应的小写字母（'a'），"
            "并依次输出转换后的小写字母及其十进制 ASCII 码值（空格分隔）。\n\n"
            "输入示例：B\n输出示例：b 98"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    char upper = '\\0', lower = '\\0';\n"
            "    if (scanf(\" %c\", &upper) != 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    lower = (char)(upper + ('a' - 'A'));\n"
            "    printf(\"%c %d\\n\", lower, lower);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    char upper = 'B';\n"
            "    char lower = (char)(upper + 32);\n"
            "    printf(\"%c 的 ASCII 码为 %d\\n\", lower, lower);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "char 本质上是 1 字节整数。ASCII 中小写字母比对应大写字母大 32（即 'a' - 'A'）；同一字符变量用 %c 按字符输出、用 %d 按整数编码输出。",
        "score": 2,
        "extra_tags": ["字符型", "ASCII"],
    },
    {
        "question_id": "TBEX0303",
        "kind": "example",
        "book_chapter": "第1~3章 顺序程序设计",
        "chapter_code": "CH01",
        "kp_code": "CH01-05",
        "title": "海伦公式求三角形面积（math.h 与格式化输入输出）",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第3章 顺序程序设计】\n"
            "输入三角形的三条边长 a、b、c（假设能构成三角形，double 类型），"
            "利用海伦公式 s = (a+b+c)/2，area = sqrt(s*(s-a)*(s-b)*(s-c)) 计算面积并保留 2 位小数输出。\n\n"
            "输入示例：3 4 5\n输出示例：6.00"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <math.h>\n"
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    double a = 0.0, b = 0.0, c = 0.0;\n"
            "    if (scanf(\"%lf %lf %lf\", &a, &b, &c) != 3) {\n"
            "        return 0;\n"
            "    }\n"
            "    double s = (a + b + c) / 2.0;\n"
            "    double area = sqrt(s * (s - a) * (s - b) * (s - c));\n"
            "    printf(\"%.2f\\n\", area);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <math.h>\n"
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    double a = 3.0, b = 4.0, c = 5.0;\n"
            "    double s = (a + b + c) / 2.0;\n"
            "    double area = sqrt(s * (s - a) * (s - b) * (s - c));\n"
            "    printf(\"area = %.2f\\n\", area);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "调用平方根函数 sqrt 需包含 <math.h>；除数写 2.0 确保浮点精度，scanf 中各变量前必须加 & 取地址。",
        "score": 2,
        "extra_tags": ["海伦公式", "math.h", "顺序结构"],
    },
    {
        "question_id": "TBHW0301",
        "kind": "homework",
        "book_chapter": "第1~3章 顺序程序设计",
        "chapter_code": "CH03",
        "kp_code": "CH03-01",
        "title": "拆解三位正整数并求各位数字之和",
        "question_type": "程序结果分析题",
        "difficulty": "入门",
        "question_content": (
            "【教材同步课后作业 · 第3章 顺序程序设计】\n"
            "阅读下面利用整除与取模拆解三位数的 C11 程序，写出其运行输出。"
        ),
        "code_content": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 479;\n"
            "    int h = n / 100;\n"
            "    int t = (n / 10) % 10;\n"
            "    int u = n % 10;\n"
            "    printf(\"%d %d\", h + t + u, u * 100 + t * 10 + h);\n"
            "    return 0;\n"
            "}\n"
        ),
        "options": _opts([("A", "20 974"), ("B", "20 479"), ("C", "16 974"), ("D", "19 947")]),
        "correct_answer": "A",
        "explanation": "h = 479/100 = 4，t = (479/10)%10 = 47%10 = 7，u = 479%10 = 9。各位和 4+7+9 = 20，逆序三位数 9*100+7*10+4 = 974。",
        "score": 2,
        "extra_tags": ["算术运算符", "取模"],
    },
    {
        "question_id": "TBHW0302",
        "kind": "homework",
        "book_chapter": "第1~3章 顺序程序设计",
        "chapter_code": "CH02",
        "kp_code": "CH02-05",
        "title": "输入圆半径与圆柱高计算几何量",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第3章 顺序程序设计】\n"
            "设圆半径 r、圆柱高 h（均为 double，通过 scanf 输入），取 PI = 3.1415926，"
            "编程依次输出圆周长、圆面积与圆柱体积（均保留 2 位小数，用空格分隔）。\n\n"
            "输入示例：1.5 3\n输出示例：9.42 7.07 21.21"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "#define PI 3.1415926\n\n"
            "int main(void) {\n"
            "    double r = 0.0, h = 0.0;\n"
            "    if (scanf(\"%lf %lf\", &r, &h) != 2) {\n"
            "        return 0;\n"
            "    }\n"
            "    double circum = 2.0 * PI * r;\n"
            "    double area = PI * r * r;\n"
            "    double volume = area * h;\n"
            "    printf(\"%.2f %.2f %.2f\\n\", circum, area, volume);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "用 #define 定义符号常量 PI，按顺序计算周长 2*PI*r、圆面积 PI*r*r 和圆柱体积 area*h，最后用 %.2f 格式化输出。",
        "score": 2,
        "extra_tags": ["顺序结构", "常量与变量"],
    },
    {
        "question_id": "TBHW0303",
        "kind": "homework",
        "book_chapter": "第1~3章 顺序程序设计",
        "chapter_code": "CH03",
        "kp_code": "CH03-05",
        "title": "前置与后置自增及复合赋值表达式求值",
        "question_type": "单项选择题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第3章 顺序程序设计】\n"
            "执行以下 C 语句序列后，变量 x 和 y 的值分别是多少？\n"
            "```c\nint x = 5, y = 0;\ny = ++x * 2;\nx += y % 5;\n```"
        ),
        "code_content": "",
        "options": _opts([("A", "x=7, y=10"), ("B", "x=8, y=12"), ("C", "x=7, y=12"), ("D", "x=6, y=10")]),
        "correct_answer": "B",
        "explanation": "++x 先使 x 变为 6，再算 6*2=12 赋给 y；随后 y%5 = 12%5 = 2，x += 2 使 x 变为 8。",
        "score": 1,
        "extra_tags": ["自增自减", "赋值运算符"],
    },

    # =========================================================================
    # 第4章 选择结构程序设计
    # =========================================================================
    {
        "question_id": "TBEX0401",
        "kind": "example",
        "book_chapter": "第4章 选择结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-02",
        "title": "闰年判定条件构造（逻辑与和逻辑或）",
        "question_type": "编程题",
        "difficulty": "入门",
        "question_content": (
            "【教材同步关键例题 · 第4章 选择结构程序设计】\n"
            "输入一个正整数年份 year，判断其是否为闰年：能被 4 整除但不能被 100 整除，或能被 400 整除。"
            "若是闰年输出 YES，否则输出 NO。\n\n"
            "输入示例：2024\n输出示例：YES"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int year = 0;\n"
            "    if (scanf(\"%d\", &year) != 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    if ((year % 4 == 0 && year % 100 != 0) || (year % 400 == 0)) {\n"
            "        printf(\"YES\\n\");\n"
            "    } else {\n"
            "        printf(\"NO\\n\");\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int year = 2000;\n"
            "    int is_leap = (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);\n"
            "    if (is_leap) {\n"
            "        printf(\"%d 是闰年\\n\", year);\n"
            "    } else {\n"
            "        printf(\"%d 不是闰年\\n\", year);\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "闰年复合逻辑条件为 (year%4==0 && year%100!=0) || (year%400==0)，其中 && 优先级高于 ||，加括号可读性更强。",
        "score": 2,
        "extra_tags": ["闰年", "逻辑运算符", "if-else"],
    },
    {
        "question_id": "TBEX0402",
        "kind": "example",
        "book_chapter": "第4章 选择结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-02",
        "title": "一元二次方程判别式分类求解",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第4章 选择结构程序设计】\n"
            "输入一元二次方程 ax² + bx + c = 0 的系数 a、b、c（假设 a ≠ 0，double 类型）。\n"
            "按判别式 disc = b*b - 4*a*c 分类处理（阈值 1e-6）：\n"
            "1. disc < -1e-6 时输出 `NO REAL ROOT`；\n"
            "2. |disc| <= 1e-6 时输出唯一实根（保留 2 位小数）；\n"
            "3. disc > 1e-6 时按从大到小输出两个实根（空格分隔，保留 2 位小数）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <math.h>\n"
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    double a = 0.0, b = 0.0, c = 0.0;\n"
            "    if (scanf(\"%lf %lf %lf\", &a, &b, &c) != 3) {\n"
            "        return 0;\n"
            "    }\n"
            "    double disc = b * b - 4.0 * a * c;\n"
            "    if (disc < -1e-6) {\n"
            "        printf(\"NO REAL ROOT\\n\");\n"
            "    } else if (fabs(disc) <= 1e-6) {\n"
            "        printf(\"%.2f\\n\", -b / (2.0 * a));\n"
            "    } else {\n"
            "        double p = -b / (2.0 * a);\n"
            "        double q = sqrt(disc) / (2.0 * fabs(a));\n"
            "        printf(\"%.2f %.2f\\n\", p + q, p - q);\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <math.h>\n"
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    double a = 1.0, b = -5.0, c = 6.0;\n"
            "    double disc = b * b - 4.0 * a * c;\n"
            "    if (disc > 1e-6) {\n"
            "        double x1 = (-b + sqrt(disc)) / (2.0 * a);\n"
            "        double x2 = (-b - sqrt(disc)) / (2.0 * a);\n"
            "        printf(\"x1=%.2f x2=%.2f\\n\", x1, x2);\n"
            "    } else if (fabs(disc) <= 1e-6) {\n"
            "        printf(\"x=%.2f\\n\", -b / (2.0 * a));\n"
            "    } else {\n"
            "        printf(\"无实根\\n\");\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "浮点数判零不能直接写 disc == 0，应使用 fabs(disc) <= 1e-6；同时分母 2.0*a 必须加括号防止优先级错误。",
        "score": 3,
        "extra_tags": ["一元二次方程", "多分支", "浮点精度"],
    },
    {
        "question_id": "TBEX0403",
        "kind": "example",
        "book_chapter": "第4章 选择结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-03",
        "title": "switch 语句实现百分制成绩转等级",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第4章 选择结构程序设计】\n"
            "输入一个 0~100 的整数分数 score，利用 `score / 10` 配合 switch 语句将其转换为五级制等级：\n"
            "90~100 输出 A，80~89 输出 B，70~79 输出 C，60~69 输出 D，0~59 输出 E；超出范围输出 ERROR。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int score = 0;\n"
            "    if (scanf(\"%d\", &score) != 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    if (score < 0 || score > 100) {\n"
            "        printf(\"ERROR\\n\");\n"
            "        return 0;\n"
            "    }\n"
            "    switch (score / 10) {\n"
            "        case 10:\n"
            "        case 9: printf(\"A\\n\"); break;\n"
            "        case 8: printf(\"B\\n\"); break;\n"
            "        case 7: printf(\"C\\n\"); break;\n"
            "        case 6: printf(\"D\\n\"); break;\n"
            "        default: printf(\"E\\n\"); break;\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int score = 92;\n"
            "    switch (score / 10) {\n"
            "        case 10:\n"
            "        case 9: printf(\"等级: A\\n\"); break;\n"
            "        case 8: printf(\"等级: B\\n\"); break;\n"
            "        case 7: printf(\"等级: C\\n\"); break;\n"
            "        case 6: printf(\"等级: D\\n\"); break;\n"
            "        default: printf(\"等级: E\\n\"); break;\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "把连续区间映射为整数 `score / 10` 后可用于 switch；case 10 与 case 9 共用同一分支是利用贯穿特性，其余分支需写 break。",
        "score": 2,
        "extra_tags": ["switch", "多分支"],
    },
    {
        "question_id": "TBHW0401",
        "kind": "homework",
        "book_chapter": "第4章 选择结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-02",
        "title": "输入三个整数按从小到大顺序输出",
        "question_type": "编程题",
        "difficulty": "入门",
        "question_content": (
            "【教材同步课后作业 · 第4章 选择结构程序设计】\n"
            "输入三个整数 a、b、c，通过条件比较与临时变量交换，使它们按从小到大顺序排列后输出（空格分隔）。\n\n"
            "输入示例：9 2 5\n输出示例：2 5 9"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int a = 0, b = 0, c = 0, t = 0;\n"
            "    if (scanf(\"%d %d %d\", &a, &b, &c) != 3) {\n"
            "        return 0;\n"
            "    }\n"
            "    if (a > b) { t = a; a = b; b = t; }\n"
            "    if (a > c) { t = a; a = c; c = t; }\n"
            "    if (b > c) { t = b; b = c; c = t; }\n"
            "    printf(\"%d %d %d\\n\", a, b, c);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "三次两两比较交换即可把最小值放进 a、次小值放进 b、最大值放进 c，结构清晰且不易漏分支。",
        "score": 2,
        "extra_tags": ["if语句", "三数排序"],
    },
    {
        "question_id": "TBHW0402",
        "kind": "homework",
        "book_chapter": "第4章 选择结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-02",
        "title": "三段分段函数求值",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第4章 选择结构程序设计】\n"
            "已知分段函数：当 x < 1 时 y = x；当 1 <= x < 10 时 y = 2x - 1；当 x >= 10 时 y = 3x - 11。\n"
            "输入整数 x，计算并输出对应的 y 值。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int x = 0, y = 0;\n"
            "    if (scanf(\"%d\", &x) != 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    if (x < 1) {\n"
            "        y = x;\n"
            "    } else if (x < 10) {\n"
            "        y = 2 * x - 1;\n"
            "    } else {\n"
            "        y = 3 * x - 11;\n"
            "    }\n"
            "    printf(\"%d\\n\", y);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "注意不要写成数学链式比较 `1 <= x < 10`（C 中会先算 `1 <= x` 得 0 或 1 再与 10 比较）。用 `else if (x < 10)` 自然覆盖 `[1, 10)`。",
        "score": 2,
        "extra_tags": ["分段函数", "if-else"],
    },
    {
        "question_id": "TBHW0403",
        "kind": "homework",
        "book_chapter": "第4章 选择结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-03",
        "title": "switch 语句缺少 break 的贯穿结果追踪",
        "question_type": "程序结果分析题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第4章 选择结构程序设计】\n"
            "分析下面含有 switch 穿透的 C11 程序，选出最终打印结果。"
        ),
        "code_content": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int k = 2, s = 0;\n"
            "    switch (k) {\n"
            "        case 1: s += 10;\n"
            "        case 2: s += 20;\n"
            "        case 3: s += 30; break;\n"
            "        default: s += 40;\n"
            "    }\n"
            "    printf(\"%d\", s);\n"
            "    return 0;\n"
            "}\n"
        ),
        "options": _opts([("A", "20"), ("B", "50"), ("C", "60"), ("D", "90")]),
        "correct_answer": "B",
        "explanation": "k=2 命中 case 2，执行 s += 20 得 20；由于 case 2 末尾没有 break，继续贯穿执行 case 3 的 s += 30 得 50，随后遇到 break 跳出。",
        "score": 2,
        "extra_tags": ["switch", "break"],
    },

    # =========================================================================
    # 第5章 循环结构程序设计
    # =========================================================================
    {
        "question_id": "TBEX0501",
        "kind": "example",
        "book_chapter": "第5章 循环结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-05",
        "title": "格雷戈里级数近似计算圆周率 π",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第5章 循环结构程序设计】\n"
            "利用公式 π/4 ≈ 1 - 1/3 + 1/5 - 1/7 + ... 计算圆周率 π 的近似值，"
            "直到最后一项的绝对值小于 1e-6 为止，输出 π（保留 6 位小数）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <math.h>\n"
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int sign = 1;\n"
            "    double deno = 1.0, sum = 0.0, term = 1.0;\n"
            "    while (fabs(term) >= 1e-6) {\n"
            "        sum += term;\n"
            "        deno += 2.0;\n"
            "        sign = -sign;\n"
            "        term = sign / deno;\n"
            "    }\n"
            "    printf(\"%.6f\\n\", sum * 4.0);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <math.h>\n"
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int sign = 1;\n"
            "    double deno = 1.0, sum = 0.0, term = 1.0;\n"
            "    while (fabs(term) >= 1e-6) {\n"
            "        sum += term;\n"
            "        deno += 2.0;\n"
            "        sign = -sign;\n"
            "        term = sign / deno;\n"
            "    }\n"
            "    printf(\"pi = %.6f\\n\", sum * 4.0);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "用 sign = -sign 交替正负号，deno 每次加 2.0 避免整数除法；循环条件使用 fabs(term) >= 1e-6 控制收敛精度。",
        "score": 2,
        "extra_tags": ["while循环", "级数求和"],
    },
    {
        "question_id": "TBEX0502",
        "kind": "example",
        "book_chapter": "第5章 循环结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-04",
        "title": "递推法输出 Fibonacci 数列前 n 项",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第5章 循环结构程序设计】\n"
            "Fibonacci 数列前两项为 1、1，从第 3 项起每项等于前两项之和（1, 1, 2, 3, 5, 8...）。\n"
            "输入正整数 n（1 <= n <= 40），用 for 循环输出前 n 项（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    long long f1 = 1, f2 = 1;\n"
            "    for (int i = 1; i <= n; i++) {\n"
            "        printf(\"%lld%c\", f1, i == n ? '\\n' : ' ');\n"
            "        long long next = f1 + f2;\n"
            "        f1 = f2;\n"
            "        f2 = next;\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 10;\n"
            "    long long f1 = 1, f2 = 1;\n"
            "    for (int i = 1; i <= n; i++) {\n"
            "        printf(\"%lld \", f1);\n"
            "        long long next = f1 + f2;\n"
            "        f1 = f2;\n"
            "        f2 = next;\n"
            "    }\n"
            "    printf(\"\\n\");\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "利用两个滑动变量 f1、f2 迭代递推，时间复杂度 O(n)、空间复杂度 O(1)，比朴素双分支递归高效得多。",
        "score": 2,
        "extra_tags": ["for循环", "Fibonacci"],
    },
    {
        "question_id": "TBEX0503",
        "kind": "example",
        "book_chapter": "第5章 循环结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-07",
        "title": "试除法判断素数（break 提前终止优化）",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第5章 循环结构程序设计】\n"
            "输入一个正整数 n，判断 n 是否为素数（质数）。如果是素数输出 `PRIME`，否则输出 `NOT PRIME`。\n"
            "注意处理 n <= 1 的边界情况，并用 `i * i <= n` 与 `break` 提高效率。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    if (scanf(\"%d\", &n) != 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    if (n <= 1) {\n"
            "        printf(\"NOT PRIME\\n\");\n"
            "        return 0;\n"
            "    }\n"
            "    int is_prime = 1;\n"
            "    for (int i = 2; i * i <= n; i++) {\n"
            "        if (n % i == 0) {\n"
            "            is_prime = 0;\n"
            "            break;\n"
            "        }\n"
            "    }\n"
            "    printf(\"%s\\n\", is_prime ? \"PRIME\" : \"NOT PRIME\");\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 29, is_prime = 1;\n"
            "    if (n <= 1) is_prime = 0;\n"
            "    for (int i = 2; i * i <= n; i++) {\n"
            "        if (n % i == 0) {\n"
            "            is_prime = 0;\n"
            "            break;\n"
            "        }\n"
            "    }\n"
            "    printf(\"%d %s素数\\n\", n, is_prime ? \"是\" : \"不是\");\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "只需试除到 sqrt(n)（写作 i*i <= n 可避免浮点误差）；一旦找到因子立刻置标志为 0 并 break 结束循环。",
        "score": 2,
        "extra_tags": ["素数", "break", "循环控制"],
    },
    {
        "question_id": "TBEX0504",
        "kind": "example",
        "book_chapter": "第5章 循环结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-08",
        "title": "输出全部三位水仙花数",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第5章 循环结构程序设计】\n"
            "水仙花数是指一个 3 位数，其各位数字立方和等于该数本身（例如 153 = 1³ + 5³ + 3³）。\n"
            "编写程序按升序输出所有三位水仙花数（每行一个）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    for (int n = 100; n <= 999; n++) {\n"
            "        int a = n / 100;\n"
            "        int b = (n / 10) % 10;\n"
            "        int c = n % 10;\n"
            "        if (a * a * a + b * b * b + c * c * c == n) {\n"
            "            printf(\"%d\\n\", n);\n"
            "        }\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    for (int n = 100; n <= 999; n++) {\n"
            "        int a = n / 100, b = (n / 10) % 10, c = n % 10;\n"
            "        if (a * a * a + b * b * b + c * c * c == n) {\n"
            "            printf(\"%d\\n\", n);\n"
            "        }\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "遍历 100~999，用整除与取模拆出百、十、个位数字，判断立方和是否等于原数（153、370、371、407）。",
        "score": 2,
        "extra_tags": ["水仙花数", "枚举"],
    },
    {
        "question_id": "TBHW0501",
        "kind": "homework",
        "book_chapter": "第5章 循环结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-05",
        "title": "辗转相除法求最大公约数与最小公倍数",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第5章 循环结构程序设计】\n"
            "输入两个正整数 m 和 n，求它们的最大公约数（GCD）和最小公倍数（LCM），用空格分隔输出。\n\n"
            "输入示例：12 18\n输出示例：6 36"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    long long m = 0, n = 0;\n"
            "    if (scanf(\"%lld %lld\", &m, &n) != 2 || m <= 0 || n <= 0) {\n"
            "        return 0;\n"
            "    }\n"
            "    long long a = m, b = n;\n"
            "    while (b != 0) {\n"
            "        long long r = a % b;\n"
            "        a = b;\n"
            "        b = r;\n"
            "    }\n"
            "    long long lcm = (m / a) * n;\n"
            "    printf(\"%lld %lld\\n\", a, lcm);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "欧几里得辗转相除法反复令 a, b = b, a%b 直到 b 为 0；最小公倍数为 (m / gcd) * n，先除后乘可防溢出。",
        "score": 2,
        "extra_tags": ["最大公约数", "while循环"],
    },
    {
        "question_id": "TBHW0502",
        "kind": "homework",
        "book_chapter": "第5章 循环结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-08",
        "title": "计算阶乘累加和 1! + 2! + ... + n!",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第5章 循环结构程序设计】\n"
            "输入正整数 n（1 <= n <= 20），计算 S = 1! + 2! + 3! + ... + n! 并输出结果（注意使用 unsigned long long / long long 防溢出）。\n\n"
            "输入示例：5\n输出示例：153"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1) {\n"
            "        return 0;\n"
            "    }\n"
            "    long long fact = 1, sum = 0;\n"
            "    for (int i = 1; i <= n; i++) {\n"
            "        fact *= i;\n"
            "        sum += fact;\n"
            "    }\n"
            "    printf(\"%lld\\n\", sum);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "利用 i! = (i-1)! * i 在单层循环内递推累乘并求和，20! 约 2.43e18，long long（最大 9.22e18）可精确容纳。",
        "score": 2,
        "extra_tags": ["阶乘求和", "循环"],
    },
    {
        "question_id": "TBHW0503",
        "kind": "homework",
        "book_chapter": "第5章 循环结构程序设计",
        "chapter_code": "CH04",
        "kp_code": "CH04-08",
        "title": "找出 1000 以内的所有完数",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步课后作业 · 第5章 循环结构程序设计】\n"
            "一个数如果恰好等于它的真因子（不含自身）之和，这个数就称为“完数”。例如 6 = 1 + 2 + 3。\n"
            "编程找出 1000 以内的所有完数，每行输出一个完数（例如 6、28、496）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    for (int n = 2; n <= 1000; n++) {\n"
            "        int sum = 0;\n"
            "        for (int d = 1; d <= n / 2; d++) {\n"
            "            if (n % d == 0) {\n"
            "                sum += d;\n"
            "            }\n"
            "        }\n"
            "        if (sum == n) {\n"
            "            printf(\"%d\\n\", n);\n"
            "        }\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "外层枚举待测整数 n，内层枚举 1 到 n/2 的潜在真因子累加求和，若等于 n 即为完数。",
        "score": 3,
        "extra_tags": ["循环嵌套", "完数"],
    },

    # =========================================================================
    # 第6章 利用数组处理批量数据
    # =========================================================================
    {
        "question_id": "TBEX0601",
        "kind": "example",
        "book_chapter": "第6章 利用数组处理批量数据",
        "chapter_code": "CH05",
        "kp_code": "CH05-05",
        "title": "冒泡排序（起泡法）对数组升序排列",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第6章 利用数组处理批量数据】\n"
            "输入整数 n（1 <= n <= 100）及 n 个整数，使用起泡法（冒泡排序）将数组按由小到大顺序排列后输出（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 0, a[100] = {0};\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1 || n > 100) {\n"
            "        return 0;\n"
            "    }\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        scanf(\"%d\", &a[i]);\n"
            "    }\n"
            "    for (int i = 0; i < n - 1; i++) {\n"
            "        int swapped = 0;\n"
            "        for (int j = 0; j < n - 1 - i; j++) {\n"
            "            if (a[j] > a[j + 1]) {\n"
            "                int tmp = a[j];\n"
            "                a[j] = a[j + 1];\n"
            "                a[j + 1] = tmp;\n"
            "                swapped = 1;\n"
            "            }\n"
            "        }\n"
            "        if (!swapped) break;\n"
            "    }\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        printf(\"%d%c\", a[i], i == n - 1 ? '\\n' : ' ');\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int a[6] = {9, 4, 7, 1, 5, 3};\n"
            "    int n = 6;\n"
            "    for (int i = 0; i < n - 1; i++) {\n"
            "        for (int j = 0; j < n - 1 - i; j++) {\n"
            "            if (a[j] > a[j + 1]) {\n"
            "                int tmp = a[j];\n"
            "                a[j] = a[j + 1];\n"
            "                a[j + 1] = tmp;\n"
            "            }\n"
            "        }\n"
            "    }\n"
            "    for (int i = 0; i < n; i++) printf(\"%d \", a[i]);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "外层共 n-1 趟比较，内层比较相邻元素 a[j] 与 a[j+1]，逆序则交换；加入 swapped 标志可在已有序时提前结束。",
        "score": 2,
        "extra_tags": ["冒泡排序", "一维数组"],
    },
    {
        "question_id": "TBEX0602",
        "kind": "example",
        "book_chapter": "第6章 利用数组处理批量数据",
        "chapter_code": "CH05",
        "kp_code": "CH05-02",
        "title": "二维数组行列互换（矩阵转置）与最大值定位",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第6章 利用数组处理批量数据】\n"
            "输入一个 2 行 3 列的整型矩阵 a[2][3]，将其行列互换存入 b[3][2] 后输出转置矩阵，"
            "最后一行输出原矩阵的最大值及其所在行号、列号（从 0 开始）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int a[2][3] = {{0}}, b[3][2] = {{0}};\n"
            "    int max_val = 0, max_r = 0, max_c = 0;\n"
            "    for (int i = 0; i < 2; i++) {\n"
            "        for (int j = 0; j < 3; j++) {\n"
            "            if (scanf(\"%d\", &a[i][j]) != 1) return 0;\n"
            "            b[j][i] = a[i][j];\n"
            "            if ((i == 0 && j == 0) || a[i][j] > max_val) {\n"
            "                max_val = a[i][j];\n"
            "                max_r = i;\n"
            "                max_c = j;\n"
            "            }\n"
            "        }\n"
            "    }\n"
            "    for (int i = 0; i < 3; i++) {\n"
            "        printf(\"%d %d\\n\", b[i][0], b[i][1]);\n"
            "    }\n"
            "    printf(\"%d %d %d\\n\", max_val, max_r, max_c);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int a[2][3] = {{1, 2, 3}, {4, 5, 6}};\n"
            "    int b[3][2];\n"
            "    for (int i = 0; i < 2; i++) {\n"
            "        for (int j = 0; j < 3; j++) {\n"
            "            b[j][i] = a[i][j];\n"
            "        }\n"
            "    }\n"
            "    for (int i = 0; i < 3; i++) {\n"
            "        printf(\"%d %d\\n\", b[i][0], b[i][1]);\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "二维数组转置核心关系为 b[j][i] = a[i][j]；用矩阵首个元素初始化 max_val 可避免全负数矩阵打擂台出错。",
        "score": 2,
        "extra_tags": ["二维数组", "矩阵转置"],
    },
    {
        "question_id": "TBEX0603",
        "kind": "example",
        "book_chapter": "第6章 利用数组处理批量数据",
        "chapter_code": "CH05",
        "kp_code": "CH05-06",
        "title": "字符数组统计一行文本中的单词个数",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第6章 利用数组处理批量数据】\n"
            "输入一行由空格分隔若干单词的字符串（长度不超过 255），统计并输出其中包含的单词数量。"
            "需能正确处理连续多个空格及首尾空格。\n\n"
            "输入示例：  I am   a student \n输出示例：4"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    char line[256] = {0};\n"
            "    if (!fgets(line, sizeof(line), stdin)) {\n"
            "        return 0;\n"
            "    }\n"
            "    int in_word = 0, count = 0;\n"
            "    for (int i = 0; line[i] != '\\0'; i++) {\n"
            "        char c = line[i];\n"
            "        if (c == ' ' || c == '\\t' || c == '\\n' || c == '\\r') {\n"
            "            in_word = 0;\n"
            "        } else if (!in_word) {\n"
            "            in_word = 1;\n"
            "            count++;\n"
            "        }\n"
            "    }\n"
            "    printf(\"%d\\n\", count);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    char s[] = \"  C   programming is fun \";\n"
            "    int in_word = 0, count = 0;\n"
            "    for (int i = 0; s[i] != '\\0'; i++) {\n"
            "        if (s[i] == ' ') {\n"
            "            in_word = 0;\n"
            "        } else if (!in_word) {\n"
            "            in_word = 1;\n"
            "            count++;\n"
            "        }\n"
            "    }\n"
            "    printf(\"单词数 = %d\\n\", count);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "用状态标志 in_word 记录当前是否处于单词内部，只在从空白进入非空白字符的跳变瞬间将单词计数加 1。",
        "score": 2,
        "extra_tags": ["字符数组", "状态机"],
    },
    {
        "question_id": "TBHW0601",
        "kind": "homework",
        "book_chapter": "第6章 利用数组处理批量数据",
        "chapter_code": "CH05",
        "kp_code": "CH05-05",
        "title": "选择法对 10 个整数升序排序",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第6章 利用数组处理批量数据】\n"
            "输入 10 个整数存入一维数组，用选择排序法将其按升序排列并输出（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int a[10] = {0};\n"
            "    for (int i = 0; i < 10; i++) {\n"
            "        if (scanf(\"%d\", &a[i]) != 1) return 0;\n"
            "    }\n"
            "    for (int i = 0; i < 9; i++) {\n"
            "        int min_idx = i;\n"
            "        for (int j = i + 1; j < 10; j++) {\n"
            "            if (a[j] < a[min_idx]) min_idx = j;\n"
            "        }\n"
            "        if (min_idx != i) {\n"
            "            int tmp = a[i];\n"
            "            a[i] = a[min_idx];\n"
            "            a[min_idx] = tmp;\n"
            "        }\n"
            "    }\n"
            "    for (int i = 0; i < 10; i++) {\n"
            "        printf(\"%d%c\", a[i], i == 9 ? '\\n' : ' ');\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "每轮在未排序区间 [i, n-1] 中找出最小元素下标 min_idx，然后只交换一次到位置 i。",
        "score": 2,
        "extra_tags": ["选择排序", "数组排序"],
    },
    {
        "question_id": "TBHW0602",
        "kind": "homework",
        "book_chapter": "第6章 利用数组处理批量数据",
        "chapter_code": "CH05",
        "kp_code": "CH05-01",
        "title": "向已排好序的数组中插入一个数",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第6章 利用数组处理批量数据】\n"
            "已知一个升序整型数组长度为 n（1 <= n <= 50），先输入 n 和 n 个升序整数，再输入待插入整数 x。\n"
            "将 x 插入合适位置使数组保持升序，并输出插入后的 n+1 个整数（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int n = 0, x = 0, a[64] = {0};\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1 || n > 50) return 0;\n"
            "    for (int i = 0; i < n; i++) scanf(\"%d\", &a[i]);\n"
            "    if (scanf(\"%d\", &x) != 1) return 0;\n"
            "    int pos = n;\n"
            "    while (pos > 0 && a[pos - 1] > x) {\n"
            "        a[pos] = a[pos - 1];\n"
            "        pos--;\n"
            "    }\n"
            "    a[pos] = x;\n"
            "    for (int i = 0; i <= n; i++) {\n"
            "        printf(\"%d%c\", a[i], i == n ? '\\n' : ' ');\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "从尾部向前扫描，把大于 x 的元素依次右移一位，腾出位置 pos 填入 x，数组预留至少 n+1 空间。",
        "score": 2,
        "extra_tags": ["一维数组", "有序插入"],
    },
    {
        "question_id": "TBHW0603",
        "kind": "homework",
        "book_chapter": "第6章 利用数组处理批量数据",
        "chapter_code": "CH05",
        "kp_code": "CH05-02",
        "title": "求 3×3 整型矩阵主对角线元素之和",
        "question_type": "编程题",
        "difficulty": "入门",
        "question_content": (
            "【教材同步课后作业 · 第6章 利用数组处理批量数据】\n"
            "输入一个 3×3 的整型矩阵，计算并输出其主对角线（行下标等于列下标）元素之和。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int a[3][3] = {{0}}, sum = 0;\n"
            "    for (int i = 0; i < 3; i++) {\n"
            "        for (int j = 0; j < 3; j++) {\n"
            "            if (scanf(\"%d\", &a[i][j]) != 1) return 0;\n"
            "            if (i == j) sum += a[i][j];\n"
            "        }\n"
            "    }\n"
            "    printf(\"%d\\n\", sum);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "3×3 矩阵主对角线元素为 a[0][0]、a[1][1]、a[2][2]，即满足 i == j 的元素。",
        "score": 2,
        "extra_tags": ["二维数组", "对角线"],
    },
    {
        "question_id": "TBHW0604",
        "kind": "homework",
        "book_chapter": "第6章 利用数组处理批量数据",
        "chapter_code": "CH08",
        "kp_code": "CH08-03",
        "title": "不使用 strcat 手动连接两个字符串",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第6章 利用数组处理批量数据】\n"
            "不使用库函数 strcat，编写程序将两个不含空格的字符串 s1 和 s2 拼接在一起并输出（假设总长不超过 200）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    char s1[256] = {0}, s2[128] = {0};\n"
            "    if (scanf(\"%127s %127s\", s1, s2) != 2) return 0;\n"
            "    int i = 0, j = 0;\n"
            "    while (s1[i] != '\\0') i++;\n"
            "    while (s2[j] != '\\0') {\n"
            "        s1[i++] = s2[j++];\n"
            "    }\n"
            "    s1[i] = '\\0';\n"
            "    printf(\"%s\\n\", s1);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "先找到 s1 的结束符 '\\0' 下标 i，再逐字符把 s2 拷贝过去，最后必须显式补上字符串结束符 '\\0'。",
        "score": 2,
        "extra_tags": ["字符串", "字符数组"],
    },

    # =========================================================================
    # 第7章 用函数实现模块化程序设计
    # =========================================================================
    {
        "question_id": "TBEX0701",
        "kind": "example",
        "book_chapter": "第7章 用函数实现模块化程序设计",
        "chapter_code": "CH06",
        "kp_code": "CH06-06",
        "title": "递归求解阶乘与汉诺塔（Hanoi）搬运问题",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第7章 用函数实现模块化程序设计】\n"
            "经典汉诺塔问题：有三根柱子 A、B、C，将 n 个盘子从 A 柱借助 B 柱全部移到 C 柱，每次只能移动一个大盘不能压小盘。\n"
            "输入盘子数 n（1 <= n <= 10），用递归函数按顺序输出每一步移动（格式：`A -> C`）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "void hanoi(int n, char from, char aux, char to) {\n"
            "    if (n == 1) {\n"
            "        printf(\"%c -> %c\\n\", from, to);\n"
            "        return;\n"
            "    }\n"
            "    hanoi(n - 1, from, to, aux);\n"
            "    printf(\"%c -> %c\\n\", from, to);\n"
            "    hanoi(n - 1, aux, from, to);\n"
            "}\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1) return 0;\n"
            "    hanoi(n, 'A', 'B', 'C');\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "void hanoi(int n, char from, char aux, char to) {\n"
            "    if (n == 1) {\n"
            "        printf(\"%c -> %c\\n\", from, to);\n"
            "        return;\n"
            "    }\n"
            "    hanoi(n - 1, from, to, aux);\n"
            "    printf(\"%c -> %c\\n\", from, to);\n"
            "    hanoi(n - 1, aux, from, to);\n"
            "}\n\n"
            "int main(void) {\n"
            "    hanoi(3, 'A', 'B', 'C');\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "把 n 个盘子的移动拆解为：先将 n-1 个从 from 借 to 移到 aux，再把第 n 个直接移到 to，最后把 n-1 个从 aux 借 from 移到 to；n==1 为递归出口。",
        "score": 3,
        "extra_tags": ["递归函数", "汉诺塔"],
    },
    {
        "question_id": "TBEX0702",
        "kind": "example",
        "book_chapter": "第7章 用函数实现模块化程序设计",
        "chapter_code": "CH06",
        "kp_code": "CH06-03",
        "title": "一维数组名作函数参数求平均分",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第7章 用函数实现模块化程序设计】\n"
            "编写函数 `double average(const double scores[], int n)`，接收成绩数组及其长度，返回平均值。\n"
            "在 main 中输入人数 n（1 <= n <= 100）和 n 个成绩，调用函数并输出平均分（保留 2 位小数）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "double average(const double scores[], int n) {\n"
            "    double sum = 0.0;\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        sum += scores[i];\n"
            "    }\n"
            "    return n > 0 ? sum / n : 0.0;\n"
            "}\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    double a[100] = {0.0};\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1 || n > 100) return 0;\n"
            "    for (int i = 0; i < n; i++) scanf(\"%lf\", &a[i]);\n"
            "    printf(\"%.2f\\n\", average(a, n));\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "double average(const double scores[], int n) {\n"
            "    double sum = 0.0;\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        sum += scores[i];\n"
            "    }\n"
            "    return sum / n;\n"
            "}\n\n"
            "int main(void) {\n"
            "    double s[5] = {85.5, 90.0, 78.5, 92.0, 88.0};\n"
            "    printf(\"平均分 = %.2f\\n\", average(s, 5));\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "数组名作参数时传递的是首元素地址（退化为指针），函数内部无法用 sizeof(scores) 获知数组长度，因此必须额外传入长度参数 n。",
        "score": 2,
        "extra_tags": ["参数传递", "数组参数"],
    },
    {
        "question_id": "TBEX0703",
        "kind": "example",
        "book_chapter": "第7章 用函数实现模块化程序设计",
        "chapter_code": "CH06",
        "kp_code": "CH06-05",
        "title": "static 静态局部变量保存跨调用累计状态",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第7章 用函数实现模块化程序设计】\n"
            "编写函数 `long long next_fact(int n)`，内部用 `static long long f = 1;` 保存累乘状态，每次调用令 `f *= n` 并返回。\n"
            "输入整数 m（1 <= m <= 12），在 main 中循环调用 1~m 并依次输出 1! 到 m!（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "long long next_fact(int n) {\n"
            "    static long long f = 1;\n"
            "    f *= n;\n"
            "    return f;\n"
            "}\n\n"
            "int main(void) {\n"
            "    int m = 0;\n"
            "    if (scanf(\"%d\", &m) != 1 || m < 1) return 0;\n"
            "    for (int i = 1; i <= m; i++) {\n"
            "        printf(\"%lld%c\", next_fact(i), i == m ? '\\n' : ' ');\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "long long next_fact(int n) {\n"
            "    static long long f = 1;\n"
            "    f *= n;\n"
            "    return f;\n"
            "}\n\n"
            "int main(void) {\n"
            "    for (int i = 1; i <= 5; i++) {\n"
            "        printf(\"%d! = %lld\\n\", i, next_fact(i));\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "static 局部变量只在程序首次进入函数时初始化一次，函数返回后内存不释放，下次调用继续保留上次的值。",
        "score": 2,
        "extra_tags": ["static", "存储类别"],
    },
    {
        "question_id": "TBHW0701",
        "kind": "homework",
        "book_chapter": "第7章 用函数实现模块化程序设计",
        "chapter_code": "CH06",
        "kp_code": "CH06-01",
        "title": "定义判素数函数并输出区间内所有素数",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第7章 用函数实现模块化程序设计】\n"
            "编写函数 `int is_prime(int n)` 判断素数（是返回 1，否返回 0）。"
            "输入两个整数 m、n（1 <= m <= n），调用该函数输出闭区间 [m, n] 内的所有素数（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int is_prime(int n) {\n"
            "    if (n <= 1) return 0;\n"
            "    for (int i = 2; i * i <= n; i++) {\n"
            "        if (n % i == 0) return 0;\n"
            "    }\n"
            "    return 1;\n"
            "}\n\n"
            "int main(void) {\n"
            "    int m = 0, n = 0, first = 1;\n"
            "    if (scanf(\"%d %d\", &m, &n) != 2) return 0;\n"
            "    for (int x = m; x <= n; x++) {\n"
            "        if (is_prime(x)) {\n"
            "            printf(\"%s%d\", first ? \"\" : \" \", x);\n"
            "            first = 0;\n"
            "        }\n"
            "    }\n"
            "    printf(\"\\n\");\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "把素数判定封装成独立函数 is_prime，主函数只负责区间遍历与格式控制，体现模块化程序设计思想。",
        "score": 2,
        "extra_tags": ["函数定义", "素数"],
    },
    {
        "question_id": "TBHW0702",
        "kind": "homework",
        "book_chapter": "第7章 用函数实现模块化程序设计",
        "chapter_code": "CH06",
        "kp_code": "CH06-06",
        "title": "递归求解 n 阶勒让德多项式 P_n(x)",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步课后作业 · 第7章 用函数实现模块化程序设计】\n"
            "勒让德多项式递归定义为：n=0 时 P0(x)=1；n=1 时 P1(x)=x；\n"
            "n>=1 时 Pn(x) = ((2n-1)*x*P_{n-1}(x) - (n-1)*P_{n-2}(x)) / n。\n"
            "输入整数 n（0 <= n <= 20）和实数 x，用递归函数计算并输出 Pn(x)（保留 2 位小数）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "double legendre(int n, double x) {\n"
            "    if (n == 0) return 1.0;\n"
            "    if (n == 1) return x;\n"
            "    return ((2 * n - 1) * x * legendre(n - 1, x) - (n - 1) * legendre(n - 2, x)) / n;\n"
            "}\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    double x = 0.0;\n"
            "    if (scanf(\"%d %lf\", &n, &x) != 2 || n < 0) return 0;\n"
            "    printf(\"%.2f\\n\", legendre(n, x));\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "按数学递推式直接写出 n==0 与 n==1 两个基准出口，再写一般项递推表达式；因为 x 是 double，分子自然按浮点除法运算。",
        "score": 3,
        "extra_tags": ["递归函数", "勒让德多项式"],
    },
    {
        "question_id": "TBHW0703",
        "kind": "homework",
        "book_chapter": "第7章 用函数实现模块化程序设计",
        "chapter_code": "CH06",
        "kp_code": "CH06-03",
        "title": "普通变量值传递与数组形参地址传递对比",
        "question_type": "程序结果分析题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第7章 用函数实现模块化程序设计】\n"
            "阅读下列 C11 代码，判断运行输出结果。"
        ),
        "code_content": (
            "#include <stdio.h>\n\n"
            "void tweak(int x, int arr[]) {\n"
            "    x += 10;\n"
            "    arr[0] += 10;\n"
            "}\n\n"
            "int main(void) {\n"
            "    int a = 5, b[2] = {5, 6};\n"
            "    tweak(a, b);\n"
            "    printf(\"%d %d\", a, b[0]);\n"
            "    return 0;\n"
            "}\n"
        ),
        "options": _opts([("A", "5 5"), ("B", "15 15"), ("C", "5 15"), ("D", "15 5")]),
        "correct_answer": "C",
        "explanation": "普通整型参数 x 是值传递，修改 x 不影响实参 a（仍为 5）；数组实参 b 传入的是首元素地址，函数内修改 arr[0] 直接改写了主函数的 b[0]（变为 15）。",
        "score": 2,
        "extra_tags": ["参数传递", "值传递"],
    },

    # =========================================================================
    # 第8章 善于利用指针
    # =========================================================================
    {
        "question_id": "TBEX0801",
        "kind": "example",
        "book_chapter": "第8章 善于利用指针",
        "chapter_code": "CH07",
        "kp_code": "CH07-06",
        "title": "指针作函数参数实现 swap 交换两变量",
        "question_type": "编程题",
        "difficulty": "入门",
        "question_content": (
            "【教材同步关键例题 · 第8章 善于利用指针】\n"
            "编写函数 `void swap(int *p1, int *p2)` 交换两个整型变量的值。\n"
            "输入两个整数 a、b，若 a < b 则调用 swap 交换，按由大到小顺序输出两数（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "void swap(int *p1, int *p2) {\n"
            "    int tmp = *p1;\n"
            "    *p1 = *p2;\n"
            "    *p2 = tmp;\n"
            "}\n\n"
            "int main(void) {\n"
            "    int a = 0, b = 0;\n"
            "    if (scanf(\"%d %d\", &a, &b) != 2) return 0;\n"
            "    if (a < b) swap(&a, &b);\n"
            "    printf(\"%d %d\\n\", a, b);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "void swap(int *p1, int *p2) {\n"
            "    int tmp = *p1;\n"
            "    *p1 = *p2;\n"
            "    *p2 = tmp;\n"
            "}\n\n"
            "int main(void) {\n"
            "    int a = 3, b = 8;\n"
            "    if (a < b) swap(&a, &b);\n"
            "    printf(\"降序结果: %d %d\\n\", a, b);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "传入变量地址 &a、&b，函数内通过解引用 *p1、*p2 读写主调函数栈帧里的变量；切忌只交换指针变量本身 p1、p2。",
        "score": 2,
        "extra_tags": ["指针与函数", "swap"],
    },
    {
        "question_id": "TBEX0802",
        "kind": "example",
        "book_chapter": "第8章 善于利用指针",
        "chapter_code": "CH07",
        "kp_code": "CH07-05",
        "title": "双指针原地逆序存放数组元素",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第8章 善于利用指针】\n"
            "编写函数 `void inv(int *x, int n)`，使用头尾双指针将长度为 n 的整型数组原地逆序。\n"
            "输入 n（1 <= n <= 100）和 n 个整数，调用 inv 后输出逆序结果（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "void inv(int *x, int n) {\n"
            "    int *i = x, *j = x + n - 1;\n"
            "    while (i < j) {\n"
            "        int tmp = *i;\n"
            "        *i = *j;\n"
            "        *j = tmp;\n"
            "        i++;\n"
            "        j--;\n"
            "    }\n"
            "}\n\n"
            "int main(void) {\n"
            "    int n = 0, a[100] = {0};\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1 || n > 100) return 0;\n"
            "    for (int k = 0; k < n; k++) scanf(\"%d\", &a[k]);\n"
            "    inv(a, n);\n"
            "    for (int k = 0; k < n; k++) {\n"
            "        printf(\"%d%c\", a[k], k == n - 1 ? '\\n' : ' ');\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "void inv(int *x, int n) {\n"
            "    int *left = x, *right = x + n - 1;\n"
            "    while (left < right) {\n"
            "        int tmp = *left;\n"
            "        *left = *right;\n"
            "        *right = tmp;\n"
            "        left++;\n"
            "        right--;\n"
            "    }\n"
            "}\n\n"
            "int main(void) {\n"
            "    int a[5] = {10, 20, 30, 40, 50};\n"
            "    inv(a, 5);\n"
            "    for (int i = 0; i < 5; i++) printf(\"%d \", a[i]);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "指针 left 指向首元素、right 指向末元素（x + n - 1），每次交换 *left 与 *right 并向中间移动，直到 left >= right。",
        "score": 2,
        "extra_tags": ["指针与数组", "双指针"],
    },
    {
        "question_id": "TBEX0803",
        "kind": "example",
        "book_chapter": "第8章 善于利用指针",
        "chapter_code": "CH07",
        "kp_code": "CH07-07",
        "title": "指针数组实现多个字符串按字典序排序",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第8章 善于利用指针】\n"
            "使用指针数组 `const char *names[5]` 存放 5 个英文单词（由用户输入或存入缓冲区后用指针指向），"
            "通过交换指针指向（不拷贝字符串内容）按字典序升序排列后逐行输出。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n"
            "#include <string.h>\n\n"
            "void sort_ptrs(const char *arr[], int n) {\n"
            "    for (int i = 0; i < n - 1; i++) {\n"
            "        int k = i;\n"
            "        for (int j = i + 1; j < n; j++) {\n"
            "            if (strcmp(arr[j], arr[k]) < 0) k = j;\n"
            "        }\n"
            "        if (k != i) {\n"
            "            const char *tmp = arr[i];\n"
            "            arr[i] = arr[k];\n"
            "            arr[k] = tmp;\n"
            "        }\n"
            "    }\n"
            "}\n\n"
            "int main(void) {\n"
            "    char buf[5][64] = {{0}};\n"
            "    const char *ptrs[5];\n"
            "    for (int i = 0; i < 5; i++) {\n"
            "        if (scanf(\"%63s\", buf[i]) != 1) return 0;\n"
            "        ptrs[i] = buf[i];\n"
            "    }\n"
            "    sort_ptrs(ptrs, 5);\n"
            "    for (int i = 0; i < 5; i++) printf(\"%s\\n\", ptrs[i]);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n"
            "#include <string.h>\n\n"
            "int main(void) {\n"
            "    const char *name[] = {\"Follow me\", \"BASIC\", \"Great Wall\", \"FORTRAN\", \"Computer\"};\n"
            "    int n = 5;\n"
            "    for (int i = 0; i < n - 1; i++) {\n"
            "        int k = i;\n"
            "        for (int j = i + 1; j < n; j++) {\n"
            "            if (strcmp(name[j], name[k]) < 0) k = j;\n"
            "        }\n"
            "        if (k != i) {\n"
            "            const char *tmp = name[i];\n"
            "            name[i] = name[k];\n"
            "            name[k] = tmp;\n"
            "        }\n"
            "    }\n"
            "    for (int i = 0; i < n; i++) printf(\"%s\\n\", name[i]);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "指针数组的每个元素存储字符串首地址，排序时只交换指针变量本身，免去了反复调用 strcpy 移动整串字符的开销。",
        "score": 3,
        "extra_tags": ["指针数组", "字符串排序"],
    },
    {
        "question_id": "TBHW0801",
        "kind": "homework",
        "book_chapter": "第8章 善于利用指针",
        "chapter_code": "CH07",
        "kp_code": "CH07-05",
        "title": "用指针实现数组元素循环右移 m 位",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步课后作业 · 第8章 善于利用指针】\n"
            "有 n 个整数（1 <= n <= 100），使前面各数顺序向后移 m 个位置，最后 m 个数变成最前面 m 个数。\n"
            "输入 n、m 及 n 个整数，编写指针函数完成循环右移并输出（空格分隔）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "void reverse_range(int *l, int *r) {\n"
            "    while (l < r) {\n"
            "        int t = *l; *l = *r; *r = t;\n"
            "        l++; r--;\n"
            "    }\n"
            "}\n\n"
            "void rotate_right(int *a, int n, int m) {\n"
            "    m %= n;\n"
            "    if (m <= 0) return;\n"
            "    reverse_range(a, a + n - 1);\n"
            "    reverse_range(a, a + m - 1);\n"
            "    reverse_range(a + m, a + n - 1);\n"
            "}\n\n"
            "int main(void) {\n"
            "    int n = 0, m = 0, a[100] = {0};\n"
            "    if (scanf(\"%d %d\", &n, &m) != 2 || n < 1 || n > 100) return 0;\n"
            "    for (int i = 0; i < n; i++) scanf(\"%d\", &a[i]);\n"
            "    rotate_right(a, n, m);\n"
            "    for (int i = 0; i < n; i++) printf(\"%d%c\", a[i], i == n - 1 ? '\\n' : ' ');\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "三次局部指针反转（整体反转 → 前 m 个反转 → 后 n-m 个反转）可在 O(n) 时间与 O(1) 额外空间内原地完成循环右移，注意先对 m 取模。",
        "score": 3,
        "extra_tags": ["指针与数组", "循环右移"],
    },
    {
        "question_id": "TBHW0802",
        "kind": "homework",
        "book_chapter": "第8章 善于利用指针",
        "chapter_code": "CH07",
        "kp_code": "CH07-06",
        "title": "指针版字符串复制函数 my_strcpy",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第8章 善于利用指针】\n"
            "编写函数 `char *my_strcpy(char *dst, const char *src)`，用字符指针将 src 指向的字符串复制到 dst（含结尾 '\\0'），并返回 dst。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "char *my_strcpy(char *dst, const char *src) {\n"
            "    char *ret = dst;\n"
            "    while ((*dst++ = *src++) != '\\0') {\n"
            "    }\n"
            "    return ret;\n"
            "}\n\n"
            "int main(void) {\n"
            "    char src[128] = {0}, dst[128] = {0};\n"
            "    if (scanf(\"%127s\", src) != 1) return 0;\n"
            "    printf(\"%s\\n\", my_strcpy(dst, src));\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "表达式 `(*dst++ = *src++) != '\\0'` 先把当前字符（包括最后的 '\\0'）赋值到目标位置，再判断是否为 '\\0'，同时移动双指针。",
        "score": 2,
        "extra_tags": ["字符指针", "strcpy"],
    },
    {
        "question_id": "TBHW0803",
        "kind": "homework",
        "book_chapter": "第8章 善于利用指针",
        "chapter_code": "CH07",
        "kp_code": "CH07-05",
        "title": "指针算术 *(p+i) 与 *p++ 取值追踪",
        "question_type": "程序结果分析题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步课后作业 · 第8章 善于利用指针】\n"
            "请追踪下面指针算术表达式在每一步中的地址变化，给出最终输出结果。"
        ),
        "code_content": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    int a[] = {2, 4, 6, 8, 10};\n"
            "    int *p = a;\n"
            "    int x = *p++;\n"
            "    int y = *(p + 2);\n"
            "    printf(\"%d %d %d\", x, *p, y);\n"
            "    return 0;\n"
            "}\n"
        ),
        "options": _opts([("A", "2 4 8"), ("B", "4 4 8"), ("C", "2 4 6"), ("D", "2 6 10")]),
        "correct_answer": "A",
        "explanation": "++ 与 * 同优先级且右结合，*p++ 等价于 *(p++)：先取 *p 即 a[0]=2 给 x，然后 p 自增指向 a[1]（值为 4）；随后 *(p+2) 访问 a[3]=8。",
        "score": 2,
        "extra_tags": ["指针运算", "优先级"],
    },

    # =========================================================================
    # 第9章 用户自己建立数据类型
    # =========================================================================
    {
        "question_id": "TBEX0901",
        "kind": "example",
        "book_chapter": "第9章 用户自己建立数据类型",
        "chapter_code": "CH09",
        "kp_code": "CH09-02",
        "title": "结构体数组存储学生信息并按成绩降序排序",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第9章 用户自己建立数据类型】\n"
            "定义包含学号（num）、姓名（name）和成绩（score）的结构体 Student。\n"
            "输入学生人数 n（1 <= n <= 50）及每名学生的学号、姓名和成绩，按成绩从高到低排序后逐行输出。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "typedef struct {\n"
            "    int num;\n"
            "    char name[32];\n"
            "    double score;\n"
            "} Student;\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    Student stu[50];\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1 || n > 50) return 0;\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        scanf(\"%d %31s %lf\", &stu[i].num, stu[i].name, &stu[i].score);\n"
            "    }\n"
            "    for (int i = 0; i < n - 1; i++) {\n"
            "        int k = i;\n"
            "        for (int j = i + 1; j < n; j++) {\n"
            "            if (stu[j].score > stu[k].score) k = j;\n"
            "        }\n"
            "        if (k != i) {\n"
            "            Student tmp = stu[i];\n"
            "            stu[i] = stu[k];\n"
            "            stu[k] = tmp;\n"
            "        }\n"
            "    }\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        printf(\"%d %s %.1f\\n\", stu[i].num, stu[i].name, stu[i].score);\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "typedef struct {\n"
            "    int num;\n"
            "    char name[32];\n"
            "    double score;\n"
            "} Student;\n\n"
            "int main(void) {\n"
            "    Student stu[3] = {\n"
            "        {101, \"Zhang\", 78.0},\n"
            "        {102, \"Li\", 95.5},\n"
            "        {103, \"Wang\", 86.0}\n"
            "    };\n"
            "    for (int i = 0; i < 2; i++) {\n"
            "        int k = i;\n"
            "        for (int j = i + 1; j < 3; j++) {\n"
            "            if (stu[j].score > stu[k].score) k = j;\n"
            "        }\n"
            "        if (k != i) { Student t = stu[i]; stu[i] = stu[k]; stu[k] = t; }\n"
            "    }\n"
            "    for (int i = 0; i < 3; i++) printf(\"%d %s %.1f\\n\", stu[i].num, stu[i].name, stu[i].score);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "同类型结构体变量之间可以直接使用 `=` 整体赋值交换，排序时只需比较 score 成员并整体交换 Student 元素。",
        "score": 2,
        "extra_tags": ["结构体数组", "typedef"],
    },
    {
        "question_id": "TBEX0902",
        "kind": "example",
        "book_chapter": "第9章 用户自己建立数据类型",
        "chapter_code": "CH09",
        "kp_code": "CH09-03",
        "title": "结构体指针建立、遍历并释放单向链表",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第9章 用户自己建立数据类型】\n"
            "定义单向链表结点 `struct Node { int num; double score; struct Node *next; };`。\n"
            "读取若干组 `(学号 成绩)`，当输入学号为 0 时结束建表；随后遍历链表逐行输出各结点，最后 free 全部动态节点。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n"
            "#include <stdlib.h>\n\n"
            "typedef struct Node {\n"
            "    int num;\n"
            "    double score;\n"
            "    struct Node *next;\n"
            "} Node;\n\n"
            "int main(void) {\n"
            "    Node *head = NULL, *tail = NULL;\n"
            "    int num = 0;\n"
            "    double score = 0.0;\n"
            "    while (scanf(\"%d\", &num) == 1 && num != 0) {\n"
            "        if (scanf(\"%lf\", &score) != 1) break;\n"
            "        Node *node = (Node *)malloc(sizeof(Node));\n"
            "        if (!node) break;\n"
            "        node->num = num;\n"
            "        node->score = score;\n"
            "        node->next = NULL;\n"
            "        if (!head) head = node;\n"
            "        else tail->next = node;\n"
            "        tail = node;\n"
            "    }\n"
            "    for (Node *p = head; p != NULL; p = p->next) {\n"
            "        printf(\"%d %.1f\\n\", p->num, p->score);\n"
            "    }\n"
            "    while (head != NULL) {\n"
            "        Node *nxt = head->next;\n"
            "        free(head);\n"
            "        head = nxt;\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n"
            "#include <stdlib.h>\n\n"
            "typedef struct Node {\n"
            "    int num;\n"
            "    double score;\n"
            "    struct Node *next;\n"
            "} Node;\n\n"
            "int main(void) {\n"
            "    Node *head = NULL, *tail = NULL;\n"
            "    int nums[3] = {101, 102, 103};\n"
            "    double scores[3] = {89.5, 93.0, 81.0};\n"
            "    for (int i = 0; i < 3; i++) {\n"
            "        Node *p = (Node *)malloc(sizeof(Node));\n"
            "        if (!p) break;\n"
            "        p->num = nums[i]; p->score = scores[i]; p->next = NULL;\n"
            "        if (!head) head = p; else tail->next = p;\n"
            "        tail = p;\n"
            "    }\n"
            "    for (Node *p = head; p != NULL; p = p->next) {\n"
            "        printf(\"%d %.1f\\n\", p->num, p->score);\n"
            "    }\n"
            "    while (head) { Node *nxt = head->next; free(head); head = nxt; }\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "用 tail 尾指针可在 O(1) 时间完成尾插；释放链表时务必先用 nxt = head->next 暂存下一节点，再 free(head)，切勿在 free 后继续访问 head->next。",
        "score": 3,
        "extra_tags": ["结构体指针", "单向链表", "malloc"],
    },
    {
        "question_id": "TBHW0901",
        "kind": "homework",
        "book_chapter": "第9章 用户自己建立数据类型",
        "chapter_code": "CH09",
        "kp_code": "CH09-01",
        "title": "定义日期结构体计算该日在本年中是第几天",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第9章 用户自己建立数据类型】\n"
            "定义一个包含年、月、日的结构体 `Date`，输入 `year month day`，计算并输出这一天是该年的第几天（需考虑闰年 2 月为 29 天）。\n\n"
            "输入示例：2024 3 1\n输出示例：61"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "typedef struct {\n"
            "    int year;\n"
            "    int month;\n"
            "    int day;\n"
            "} Date;\n\n"
            "int is_leap(int y) {\n"
            "    return (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0);\n"
            "}\n\n"
            "int main(void) {\n"
            "    Date d = {0, 0, 0};\n"
            "    int days[13] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};\n"
            "    if (scanf(\"%d %d %d\", &d.year, &d.month, &d.day) != 3) return 0;\n"
            "    if (is_leap(d.year)) days[2] = 29;\n"
            "    int total = d.day;\n"
            "    for (int m = 1; m < d.month && m <= 12; m++) total += days[m];\n"
            "    printf(\"%d\\n\", total);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "用每月天数查表数组累计前 month-1 个月的天数，若为闰年将 2 月修正为 29 天，最后加上 d.day。",
        "score": 2,
        "extra_tags": ["结构体", "日期计算"],
    },
    {
        "question_id": "TBHW0902",
        "kind": "homework",
        "book_chapter": "第9章 用户自己建立数据类型",
        "chapter_code": "CH09",
        "kp_code": "CH09-02",
        "title": "统计多科学生成绩平均分及最高分学生",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步课后作业 · 第9章 用户自己建立数据类型】\n"
            "有 n 名学生（1 <= n <= 50），每名学生包含学号、姓名和 3 门课成绩。"
            "输入数据后，计算并输出每门课的全体平均分（3 个数保留 2 位小数）以及总分最高学生的学号、姓名和平均分。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "typedef struct {\n"
            "    int num;\n"
            "    char name[32];\n"
            "    double s[3];\n"
            "    double avg;\n"
            "} Student;\n\n"
            "int main(void) {\n"
            "    int n = 0;\n"
            "    Student a[50];\n"
            "    if (scanf(\"%d\", &n) != 1 || n < 1 || n > 50) return 0;\n"
            "    double sum_course[3] = {0.0, 0.0, 0.0};\n"
            "    int best = 0;\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        scanf(\"%d %31s %lf %lf %lf\", &a[i].num, a[i].name, &a[i].s[0], &a[i].s[1], &a[i].s[2]);\n"
            "        a[i].avg = (a[i].s[0] + a[i].s[1] + a[i].s[2]) / 3.0;\n"
            "        for (int c = 0; c < 3; c++) sum_course[c] += a[i].s[c];\n"
            "        if (a[i].avg > a[best].avg) best = i;\n"
            "    }\n"
            "    printf(\"%.2f %.2f %.2f\\n\", sum_course[0] / n, sum_course[1] / n, sum_course[2] / n);\n"
            "    printf(\"%d %s %.2f\\n\", a[best].num, a[best].name, a[best].avg);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "输入时同步累加每门课总分与个人平均分，打擂台记录平均分最高学生下标 best 即可一次扫描完成全部统计。",
        "score": 3,
        "extra_tags": ["结构体数组", "成绩统计"],
    },

    # =========================================================================
    # 第10章 对文件的输入输出
    # =========================================================================
    {
        "question_id": "TBEX1001",
        "kind": "example",
        "book_chapter": "第10章 对文件的输入输出",
        "chapter_code": "CH10",
        "kp_code": "CH10-07",
        "title": "fopen / fgetc / fputc / fclose 逐字符复制文本文件",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步关键例题 · 第10章 对文件的输入输出】\n"
            "编写函数 `int copy_file(const char *src_path, const char *dst_path)`，"
            "使用 `fopen`、`fgetc`、`fputc` 和 `fclose` 将源文件逐字符复制到目标文件（注意用 `int` 接收 `fgetc` 返回值以正确判断 `EOF`）。"
            "成功返回 0，打开失败返回 -1。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "int copy_file(const char *src_path, const char *dst_path) {\n"
            "    FILE *in = fopen(src_path, \"r\");\n"
            "    if (!in) return -1;\n"
            "    FILE *out = fopen(dst_path, \"w\");\n"
            "    if (!out) {\n"
            "        fclose(in);\n"
            "        return -1;\n"
            "    }\n"
            "    int ch;\n"
            "    while ((ch = fgetc(in)) != EOF) {\n"
            "        fputc(ch, out);\n"
            "    }\n"
            "    fclose(in);\n"
            "    fclose(out);\n"
            "    return 0;\n"
            "}\n\n"
            "int main(void) {\n"
            "    /* 示例调用：copy_file(\"in.txt\", \"out.txt\") */\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "int copy_file(const char *src_path, const char *dst_path) {\n"
            "    FILE *in = fopen(src_path, \"r\");\n"
            "    if (!in) return -1;\n"
            "    FILE *out = fopen(dst_path, \"w\");\n"
            "    if (!out) { fclose(in); return -1; }\n"
            "    int ch;\n"
            "    while ((ch = fgetc(in)) != EOF) {\n"
            "        fputc(ch, out);\n"
            "    }\n"
            "    fclose(in);\n"
            "    fclose(out);\n"
            "    return 0;\n"
            "}\n\n"
            "int main(void) {\n"
            "    printf(\"copy_file ready: %d\\n\", copy_file(\"none.txt\", \"out.txt\"));\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "打开第二个文件失败时要先关闭已打开的第一个文件；用 int 接收 fgetc 返回值防止 char 无法区分 0xFF 与 EOF(-1)；循环条件直接判断 != EOF。",
        "score": 2,
        "extra_tags": ["文件读写", "fgetc"],
    },
    {
        "question_id": "TBEX1002",
        "kind": "example",
        "book_chapter": "第10章 对文件的输入输出",
        "chapter_code": "CH10",
        "kp_code": "CH10-07",
        "title": "fprintf / fscanf 格式化读写结构体记录文件",
        "question_type": "编程题",
        "difficulty": "中等",
        "question_content": (
            "【教材同步关键例题 · 第10章 对文件的输入输出】\n"
            "编写程序片段：将学生数组（学号、姓名、成绩）通过 `fprintf` 写入 `scores.txt`，"
            "再以只读模式重新打开并用 `fscanf(...) == 3` 循环读回打印到屏幕。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <stdio.h>\n\n"
            "typedef struct {\n"
            "    int id;\n"
            "    char name[32];\n"
            "    double score;\n"
            "} Record;\n\n"
            "int main(void) {\n"
            "    Record list[2] = {{1001, \"Alice\", 91.5}, {1002, \"Bob\", 84.0}};\n"
            "    FILE *fp = fopen(\"scores.txt\", \"w\");\n"
            "    if (!fp) return 1;\n"
            "    for (int i = 0; i < 2; i++) {\n"
            "        fprintf(fp, \"%d %s %.1f\\n\", list[i].id, list[i].name, list[i].score);\n"
            "    }\n"
            "    fclose(fp);\n\n"
            "    fp = fopen(\"scores.txt\", \"r\");\n"
            "    if (!fp) return 1;\n"
            "    Record cur;\n"
            "    while (fscanf(fp, \"%d %31s %lf\", &cur.id, cur.name, &cur.score) == 3) {\n"
            "        printf(\"%d %s %.1f\\n\", cur.id, cur.name, cur.score);\n"
            "    }\n"
            "    fclose(fp);\n"
            "    return 0;\n"
            "}\n"
        ),
        "example_code": (
            "#include <stdio.h>\n\n"
            "typedef struct {\n"
            "    int id;\n"
            "    char name[32];\n"
            "    double score;\n"
            "} Record;\n\n"
            "int main(void) {\n"
            "    Record list[2] = {{1001, \"Alice\", 91.5}, {1002, \"Bob\", 84.0}};\n"
            "    FILE *fp = fopen(\"scores.txt\", \"w\");\n"
            "    if (!fp) return 1;\n"
            "    for (int i = 0; i < 2; i++) {\n"
            "        fprintf(fp, \"%d %s %.1f\\n\", list[i].id, list[i].name, list[i].score);\n"
            "    }\n"
            "    fclose(fp);\n\n"
            "    fp = fopen(\"scores.txt\", \"r\");\n"
            "    if (!fp) return 1;\n"
            "    Record cur;\n"
            "    while (fscanf(fp, \"%d %31s %lf\", &cur.id, cur.name, &cur.score) == 3) {\n"
            "        printf(\"%d %s %.1f\\n\", cur.id, cur.name, cur.score);\n"
            "    }\n"
            "    fclose(fp);\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "用 fscanf 的成功匹配项数（== 3）作为循环控制条件，可避免到达文件尾时多读出一条重复数据。",
        "score": 2,
        "extra_tags": ["fprintf", "fscanf"],
    },
    {
        "question_id": "TBHW1001",
        "kind": "homework",
        "book_chapter": "第10章 对文件的输入输出",
        "chapter_code": "CH10",
        "kp_code": "CH10-07",
        "title": "读取文本并将小写字母转为大写后写入新文件",
        "question_type": "编程题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第10章 对文件的输入输出】\n"
            "编写函数 `int to_upper_file(const char *src, const char *dst)`："
            "读取 src 文件内容，将其中的小写英文字母全部转为大写字母后写入 dst 文件（其余字符保持不变）。"
        ),
        "code_content": STARTER_C11,
        "options": [],
        "correct_answer": (
            "#include <ctype.h>\n"
            "#include <stdio.h>\n\n"
            "int to_upper_file(const char *src, const char *dst) {\n"
            "    FILE *in = fopen(src, \"r\");\n"
            "    if (!in) return -1;\n"
            "    FILE *out = fopen(dst, \"w\");\n"
            "    if (!out) { fclose(in); return -1; }\n"
            "    int ch;\n"
            "    while ((ch = fgetc(in)) != EOF) {\n"
            "        fputc(toupper(ch), out);\n"
            "    }\n"
            "    fclose(in);\n"
            "    fclose(out);\n"
            "    return 0;\n"
            "}\n\n"
            "int main(void) {\n"
            "    return 0;\n"
            "}\n"
        ),
        "explanation": "使用 <ctype.h> 的 toupper(ch) 可安全地将小写字母转大写，对非小写字符原样返回；同时用 int 接收 fgetc 防止误判 EOF。",
        "score": 2,
        "extra_tags": ["文件读写", "大小写转换"],
    },
    {
        "question_id": "TBHW1002",
        "kind": "homework",
        "book_chapter": "第10章 对文件的输入输出",
        "chapter_code": "CH10",
        "kp_code": "CH10-08",
        "title": "找错：while (!feof(fp)) 导致尾部多输出一次",
        "question_type": "找错题",
        "difficulty": "简单",
        "question_content": (
            "【教材同步课后作业 · 第10章 对文件的输入输出】\n"
            "下面用于逐字符打印文本文件的代码存在经典逻辑缺陷，导致文件末尾常会多输出一次异常字符（如 -1/ÿ）。以下哪项诊断与修改正确？"
        ),
        "code_content": (
            "#include <stdio.h>\n\n"
            "void dump(FILE *fp) {\n"
            "    char ch;\n"
            "    while (!feof(fp)) {\n"
            "        ch = (char)fgetc(fp);\n"
            "        putchar(ch);\n"
            "    }\n"
            "}\n"
        ),
        "options": _opts([
            ("A", "feof 只有在读取失败后才置真，应改为 int ch; while ((ch = fgetc(fp)) != EOF) putchar(ch);"),
            ("B", "putchar 不能用于文件字符输出，必须改成 printf(\"%s\", ch)"),
            ("C", "while (!feof(fp)) 漏掉了 rewind(fp)，应先重置文件指针"),
            ("D", "fgetc 返回最后一个有效字符时 feof 就已经为真，会漏读最后一个字符"),
        ]),
        "correct_answer": "A",
        "explanation": "C 标准规定 feof(fp) 仅在上一次读取操作越过文件末尾并触发 EOF 后才返回非零，因此 while (!feof(fp)) 会在末尾多进入一次循环，把 EOF 也当成字符输出。",
        "score": 2,
        "extra_tags": ["feof", "文件结束判断"],
    },
]

from .textbook_tan5_extra import EXTRA_TEXTBOOK_ITEMS  # noqa: E402

TEXTBOOK_ITEMS.extend(EXTRA_TEXTBOOK_ITEMS)
