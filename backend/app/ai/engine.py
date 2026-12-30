"""AI 引擎：大模型调用 + 增强版内置 C11 规则/知识库/gcc 静态诊断引擎 + 受限 C 代码执行。"""
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import httpx

from ..config import settings
from .c_interpreter import run_source

COMPILE_ERROR_HINTS = [
    ("expected ';'", "分号缺失：检查上一行语句结尾，尤其是结构体定义、for 头部和 printf/scanf 调用之后。"),
    ("expected ',' or ';'", "分号或逗号缺失：检查上一行语句结尾是否漏写了分号 `;`（或声明语句中漏写逗号）。"),
    ("expected ')'", "右括号缺失：检查条件判断或函数调用的括号是否成对闭合。"),
    ("expected '}'", "右花括号缺失：检查函数体或 if/for/while 代码块是否漏掉 `}`。"),
    ("undeclared", "标识符未声明：变量或函数在使用前必须先定义/包含头文件，检查拼写与作用域。"),
    ("implicit declaration", "函数未声明：C11 要求先声明后调用，请补充 `#include <stdio.h>` / `<string.h>` / `<math.h>` / `<stdlib.h>` 或函数原型。"),
    ("format '%", "格式符与参数类型不匹配：int 用 %d、double 用 %f（scanf 用 %lf）、size_t 用 %zu、字符串用 %s、指针用 %p。"),
    ("conflicting types", "函数声明与定义类型冲突：检查返回类型和参数列表是否一致。"),
    ("subscripted value is neither array nor pointer", "下标运算错误：只有数组或指针才能使用 `[i]` 下标访问。"),
    ("invalid type argument of unary '*'", "解引用错误：只能对指针类型使用 `*p`，普通整型变量不能解引用。"),
    ("segmentation fault", "段错误：常见原因是空指针解引用、数组越界、scanf 漏写 `&` 或访问已释放内存。"),
    ("division by zero", "除零错误：检查除数或取模右操作数是否可能为 0。"),
    ("too few arguments", "实参数量不足：检查函数调用传入的参数个数是否与定义一致。"),
    ("too many arguments", "实参数量过多：检查函数调用或 printf/scanf 的占位符与参数个数是否匹配。"),
    ("lvalue required", "赋值左侧不是可修改的左值：常量、表达式或数组名不能放在 `=` 左侧被重新赋值。"),
    ("stray", "存在非法字符：常见原因是混入了中文全角引号、中文分号或不可见字符。"),
    ("redefinition", "重复定义：同名变量或函数在同一作用域内被定义了多次。"),
    ("control reaches end of non-void function", "非 void 函数可能缺少 return 返回值。"),
    ("unused variable", "存在未使用的变量：可检查是否写错了变量名或遗漏了计算步骤。"),
    ("指针越界", "指针/数组下标越界：长度为 n 的数组合法下标范围是 `0 ~ n-1`。"),
    ("步数上限", "疑似死循环：检查 while/for 循环条件及循环变量是否按预期朝终止方向变化。"),
]

CODE_PATTERNS = [
    (r"void\s+main\s*\(", "标准 C11 要求 main 返回 int，请改为 `int main(void)` 并加上 `return 0;`。"),
    (r"scanf\s*\([^)]*%[dcfu][^;]*,\s*[A-Za-z_]\w*\s*(?:,|\))", "检查 scanf：读取普通基本类型变量时参数前必须加取地址符 `&`（例如 `scanf(\"%d\", &x)`）。"),
    (r"\bif\s*\([^)]*[^=!<>]=\s*[^=)]", "条件判断中疑似把 `==` 误写成了赋值 `=`，这会导致条件恒按赋值后结果判定。"),
    (r"\bwhile\s*\(\s*1\s*\)", "检测到 `while (1)` 死循环写法，请确认循环体内部有明确可到达的 `break` 或 `return`。"),
    (r"\bfree\s*\(\s*([A-Za-z_]\w*)\s*\)", "调用 `free(p)` 后建议紧跟 `p = NULL;`，防止后续误用变成悬空指针或二次释放。"),
    (r"\bgets\s*\(", "`gets()` 因无缓冲区边界检查已在 C11 标准移除，请改用 `fgets(buf, sizeof(buf), stdin)`。"),
    (r"\bfeof\s*\(", "注意 `while (!feof(fp))` 会在文件末尾多执行一次，建议改为判断 `fgetc/fgets/fscanf` 的返回值。"),
]

DANGEROUS_PATTERNS = [
    (r"\bsystem\s*\(", "system() 调用"),
    (r"\bpopen\s*\(", "popen() 调用"),
    (r"\bexec[lvpe]*\s*\(", "exec 系列调用"),
    (r"\bfork\s*\(", "fork() 调用"),
    (r"\b(remove|unlink|rename)\s*\(", "文件删除/重命名调用"),
    (r"#\s*include\s*[<\"](unistd\.h|sys/|windows\.h|dirent\.h|dlfcn\.h)", "系统级头文件"),
    (r"\b(socket|connect|listen)\s*\(", "网络调用"),
    (r"__asm|asm\s*\(", "内联汇编"),
]

# 常见 C 语言问答与对比直答库（无大模型密钥时也能给出精准、可执行讲解）
FAQ_RULES: list[tuple[tuple[str, ...], str]] = [
    (("sizeof", "strlen"),
     "【sizeof 与 strlen 的核心区别】\n"
     "1. `sizeof` 是**编译期运算符**，计算变量或类型占用的**总内存字节数**（包含字符串结尾的 `'\\0'`，或整个数组容量）；返回 `size_t`，打印用 `%zu`。\n"
     "2. `strlen` 是 `<string.h>` 中的**库函数**，在运行时从首地址向后扫描直到遇到第一个 `'\\0'`，统计**有效字符个数（不含 `'\\0'`）**。\n"
     "示例：`char s[10] = \"abc\";` → `sizeof(s)` 为 `10`（若为 `char s[]=\"abc\"` 则为 `4`），而 `strlen(s)` 始终为 `3`。\n"
     "注意：数组作为函数形参时会退化为指针，此时函数内 `sizeof(s)` 只是指针大小（64位下为 8 字节）。"),
    (("指针", "数组"),
     "【指针与数组的区别与联系】\n"
     "1. 联系：表达式中数组名 `a` 通常会隐式转换为指向首元素的指针 `&a[0]`，因此 `*(a + i)` 等价于 `a[i]`。\n"
     "2. 区别：\n"
     "   · **本质不同**：数组是一段连续同类型元素空间，数组名是**不可修改的常量地址**（不能写 `a++` 或 `a = p`）；指针是存放地址的**变量**（可以 `p++` 改变指向）。\n"
     "   · **sizeof 不同**：`sizeof(数组)` 是整个数组字节数；`sizeof(指针)` 固定是指针自身宽度（4 或 8 字节）。\n"
     "   · **字符串常量**：`char a[] = \"hi\";` 可修改 `a[0]`；`const char *p = \"hi\";` 指向只读常量区，不可修改 `*p`。"),
    (("值传递", "地址传递", "传值", "传址"),
     "【值传递与地址传递（指针参数）】\n"
     "1. **值传递**：C 语言普通参数默认传递实参的**副本**，函数内修改形参不会影响主调函数中的实参变量。\n"
     "2. **传址（指针参数）**：将变量地址 `&x` 传入 `int *p`，函数内部通过解引用 `*p` 可以直接读写主调函数的原变量（如 `swap(&a, &b)`）。\n"
     "3. **数组传参**：传入的是数组首元素地址，因此函数内修改 `arr[i]` 会直接改变实参数组元素。"),
    (("++i", "i++", "自增", "自减"),
     "【前置 ++i 与后置 i++ 的区别】\n"
     "1. `++i`：**先自增 1，再使用新值**参与当前表达式。\n"
     "2. `i++`：**先使用原值**参与当前表达式，随后再将 `i` 加 1。\n"
     "3. 在独立语句（如 `for` 的步进表达式 `i++` / `++i`）中效果相同；**切忌在同一表达式中对同一变量多次自增**（如 `i = i++` 或 `printf(\"%d %d\", i++, ++i)`），这属于未定义行为。"),
    (("break", "continue"),
     "【break 与 continue 的区别】\n"
     "1. `break`：**立即终止并跳出**当前所在的最内层循环（或 `switch` 语句）。\n"
     "2. `continue`：**仅跳过本次循环剩余语句**，直接进入下一次循环条件判断（在 `for` 循环中会先执行步进表达式如 `i++`）。"),
    (("while", "do-while", "do while", "循环"),
     "【三种循环的选择与区别】\n"
     "1. `for (初值; 条件; 步进)`：适合循环次数已知或下标遍历的场景。\n"
     "2. `while (条件)`：先判断后执行，条件初始为假时循环体 **0 次也不执行**。\n"
     "3. `do { ... } while (条件);`：先执行再判断，循环体**至少执行 1 次**，注意末尾必须有分号 `;`。\n"
     "排查循环 bug 的 3 个要点：初始值是否正确、边界是 `<` 还是 `<=`、循环变量是否一定朝终止条件变化。"),
    (("malloc", "calloc", "realloc", "free", "动态内存"),
     "【动态内存管理 malloc / calloc / realloc / free】\n"
     "1. `malloc(bytes)`：在堆区申请 `bytes` 字节，**内容未初始化**（垃圾值），返回 `void*`，失败返回 `NULL`。\n"
     "2. `calloc(n, size)`：申请 `n * size` 字节并**自动全部清零**。\n"
     "3. `realloc(p, new_bytes)`：调整已有堆块大小；务必先用临时指针 `tmp = realloc(p, ...)` 接收，判非空后再赋回 `p`，防止失败时丢失原指针造成内存泄漏。\n"
     "4. 使用前必须判空 `if (!p)`，用完必须 `free(p); p = NULL;`。"),
    (("结构体", "共用体", "struct", "union"),
     "【结构体 struct 与共用体 union 的区别】\n"
     "1. `struct`：每个成员拥有**各自独立**的存储空间，总大小 ≥ 各成员之和（需考虑内存对齐）；同类型结构体变量可用 `=` 整体赋值，结构体指针用 `p->成员` 访问。\n"
     "2. `union`：所有成员**共享同一段起始内存**，总大小由最大成员及对齐决定；某一时刻只有一个成员的值有效。"),
    (("冒泡", "选择排序", "排序"),
     "【冒泡排序 vs 选择排序核心思路】\n"
     "1. **冒泡排序**：相邻两元素 `a[j]` 与 `a[j+1]` 比较，逆序即交换，每趟把当前最大值“浮”到末尾（`j < n - 1 - i`）；可加 `swapped` 标志在有序时提前退出。\n"
     "2. **选择排序**：每趟在 `[i, n-1]` 中找出最小值下标 `min_idx`，一轮扫描结束后只交换一次 `a[i]` 与 `a[min_idx]`。\n"
     "两者平均时间复杂度均为 O(n²)，注意内层和外层边界避免 `j + 1` 越界。"),
    (("二分查找", "折半查找"),
     "【二分查找（折半查找）关键要点】\n"
     "1. 前提条件：数组必须**有序**（如升序）。\n"
     "2. 区间写法（闭区间 `[l, r]`）：初始化 `l = 0, r = n - 1`，循环条件 `while (l <= r)`；\n"
     "   `mid = l + (r - l) / 2;`（防整数相加溢出）；命中返回 `mid`，若 `a[mid] < target` 则 `l = mid + 1`，否则 `r = mid - 1`。"),
    (("段错误", "野指针", "空指针", "越界"),
     "【段错误（Segmentation Fault）与野指针排查清单】\n"
     "1. `scanf(\"%d\", x)` 漏掉 `&` 把变量值当成了内存地址。\n"
     "2. 局部指针未初始化（野指针）或为 `NULL` 时直接解引用 `*p`。\n"
     "3. 数组下标越界访问（例如长度为 `n` 却访问了 `a[n]`，或循环少写了 `- 1`）。\n"
     "4. 字符串缓冲区太小，或缺少结尾 `'\\0'` 导致 `printf(\"%s\")`/`strcpy` 越界。\n"
     "5. 使用已 `free` 的指针（悬空指针）。"),
    (("scanf", "乱码", "缓冲区", "换行"),
     "【scanf / 字符输入与输出常见问题】\n"
     "1. `scanf(\"%c\", &ch)` 会把前一次输入留下的回车 `'\\n'` 当成字符读入，可在 `%c` 前加空格写成 `scanf(\" %c\", &ch)` 自动跳过空白符。\n"
     "2. `scanf` 读 `float` 用 `%f`，读 `double` 必须用 `%lf`；而 `printf` 输出浮点统一用 `%f` 或 `%.2f`。\n"
     "3. 读含空格的整行字符串请用 `fgets(buf, sizeof(buf), stdin)`，避免已被 C11 废除的 `gets()`。"),
    (("feof", "fopen", "文件"),
     "【C 文件操作要点与 feof 常见坑】\n"
     "1. 打开文件后必须先判空：`FILE *fp = fopen(path, \"r\"); if (!fp) return -1;`。\n"
     "2. 读取文本不要写 `while (!feof(fp))`，因为 `feof` 是在读取函数越过文件尾返回 `EOF` 后才置真的，会导致末尾多循环一次；正确写法是用 `int ch; while ((ch = fgetc(fp)) != EOF)` 或 `while (fscanf(...) == 匹配项数)`。\n"
     "3. 读写结束务必调用 `fclose(fp)` 刷新缓冲区并释放句柄。"),
    (("递归", "hanoi", "汉诺塔", "阶乘"),
     "【递归函数设计三要素】\n"
     "1. **基准终止条件**：如 `if (n <= 1) return 1;`，没有出口会导致无限递归和栈溢出。\n"
     "2. **问题规模缩小**：每次递归调用必须向终止条件收敛（如 `n - 1`）。\n"
     "3. **状态组合**：用小规模子问题的返回值拼出当前问题的解。"),
    (("static", "全局变量", "局部变量", "存储类别"),
     "【static 与变量存储类别】\n"
     "1. `static` 修饰**局部变量**：作用域仍在函数内，但生命周期贯穿整个程序，只在首次进入时初始化一次，下次调用保留上次结果。\n"
     "2. `static` 修饰**全局变量/函数**：将其链接属性限制为仅当前 `.c` 源文件可见，避免多文件命名冲突。"),
    (("宏", "define", "预处理"),
     "【#define 宏定义常见陷阱】\n"
     "1. 宏只是预处理器的纯文本替换，末尾**不要加分号**。\n"
     "2. 带参宏的**每个参数和整体**都必须加括号，例如 `#define SQ(x) ((x) * (x))`，否则 `SQ(2 + 3)` 会展开成 `2 + 3 * 2 + 3 = 11`。"),
    (("位运算", "按位", "移位"),
     "【C 语言位运算速查】\n"
     "`&` 按位与（清零/取某位）、`|` 按位或（置 1）、`^` 按位异或（翻转/找唯一落单数）、`~` 按位取反、`<<` 左移（乘 2^k）、`>>` 右移。\n"
     "实用技巧：判奇偶 `(n & 1)`；清零最低位 1 `n & (n - 1)`；建议对无符号整型 `unsigned int` 做位运算以避免符号位右移差异。"),
]

# 关键词 → 知识点代码/名称提示，解决用户用通俗词提问时的匹配问题
KP_KEYWORD_HINTS: list[tuple[tuple[str, ...], str]] = [
    (("指针", "指向", "*p", "&", "地址"), "指针"),
    (("二级指针", "**"), "二级指针"),
    (("数组", "下标", "矩阵", "二维"), "数组"),
    (("冒泡", "选择排序", "排序", "二分"), "排序"),
    (("字符串", "strcpy", "strcmp", "strcat", "strlen"), "字符串"),
    (("函数", "形参", "实参", "原型"), "函数"),
    (("递归",), "递归"),
    (("结构体", "struct", "链表"), "结构体"),
    (("共用体", "union"), "共用体"),
    (("枚举", "enum"), "枚举"),
    (("malloc", "calloc", "realloc", "free", "动态内存"), "malloc"),
    (("文件", "fopen", "fclose", "fgetc", "fprintf", "feof"), "文件"),
    (("for", "while", "do-while", "循环"), "循环"),
    (("if", "else", "switch", "分支", "选择"), "if"),
    (("printf", "scanf", "输入", "输出", "格式"), "printf"),
    (("int", "float", "double", "char", "数据类型", "转换"), "数据类型"),
    (("运算符", "优先级", "自增", "取模", "逻辑"), "运算符"),
    (("预处理", "宏", "#define", "#include"), "预处理"),
    (("位运算",), "位运算"),
    (("static", "extern", "存储类别"), "存储类别"),
]


def _find_provider_config(db):
    from ..models import AiConfig
    row = db.query(AiConfig).filter(AiConfig.is_active.is_(True)).order_by(AiConfig.created_at.desc()).first()
    return row


def ai_status(db) -> dict:
    row = _find_provider_config(db)
    if row and row.api_key_encrypted:
        return {"configured": True, "source": "database", "provider": row.provider,
                "model": row.model_name, "base_url": row.base_url}
    if settings.ai_api_key:
        return {"configured": True, "source": "environment", "provider": settings.ai_provider or "openai",
                "model": settings.ai_model, "base_url": settings.ai_base_url}
    return {"configured": False, "source": "none", "provider": "", "model": "", "base_url": ""}


def _call_llm(db, prompt: str, max_tokens: int = 1200, temperature: float = 0.3) -> str:
    row = _find_provider_config(db)
    if row and row.api_key_encrypted:
        api_key, model, base_url = row.api_key_encrypted, row.model_name, row.base_url
    else:
        api_key, model, base_url = settings.ai_api_key, settings.ai_model, settings.ai_base_url
    if not api_key:
        raise RuntimeError("未配置大模型密钥")
    url = (base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
    payload = {
        "model": model or "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "你是 C 语言教学助手，回答简洁、准确、有教学价值。使用中文。"},
            {"role": "user", "content": prompt[:6000]},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    with httpx.Client(timeout=30.0) as client:
        response = client.post(
            url,
            json=payload,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        )
        response.raise_for_status()
        data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def _gcc_syntax_diagnose(code: str) -> tuple[list[str], list[str], bool]:
    """仅调用 gcc -fsyntax-only 检查语法和警告（绝不生成/运行二进制）。"""
    compiler = shutil.which("gcc")
    if not compiler or not code.strip():
        return [], [], False
    tmp = tempfile.mkdtemp(prefix="clo_diag_")
    try:
        src = Path(tmp) / "snippet.c"
        src.write_text(code, encoding="utf-8")
        try:
            proc = subprocess.run(
                [compiler, "-std=c11", "-fsyntax-only", "-Wall", "-Wextra", "snippet.c"],
                cwd=tmp,
                capture_output=True,
                text=True,
                timeout=8,
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
        except subprocess.TimeoutExpired:
            return [], [], True

        errs, warns = [], []
        for raw in (proc.stderr or "").splitlines():
            line = raw.strip()
            if not line or line.startswith("snippet.c: In function"):
                continue
            cleaned = line.replace("snippet.c:", "第 ")
            cleaned = re.sub(r"^第 (\d+):(\d+):", r"第 \1 行第 \2 列:", cleaned)
            if ": error:" in line or ": fatal error:" in line:
                errs.append(cleaned)
            elif ": warning:" in line:
                warns.append(cleaned)
        return errs[:5], warns[:4], True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _match_error_hints(text: str) -> list[str]:
    low = text.lower()
    matched = [hint for key, hint in COMPILE_ERROR_HINTS if key.lower() in low]
    return list(dict.fromkeys(matched))[:4]


def _analyze_code_block(code: str) -> str:
    """结合 gcc -fsyntax-only、常见缺陷模式和结构特征给出针对性代码分析。"""
    stripped = code.strip()
    is_starter = "请在此编写" in stripped and stripped.count("\n") <= 8
    findings: list[str] = []

    if is_starter:
        findings.append("· 当前编辑器还是空白答题模板，尚未编写解题逻辑。")
        findings.append("· 建议按「1. 定义并读入输入变量 → 2. 实现核心分支/循环/函数逻辑 → 3. 按题干格式 printf 输出」三步开始编写。")
        return "【代码分析】\n" + "\n".join(findings)

    errs, warns, has_gcc = _gcc_syntax_diagnose(code)
    if errs:
        findings.append("· 编译语法错误（gcc -std=c11）：\n  " + "\n  ".join(errs))
        hints = _match_error_hints("\n".join(errs))
        if hints:
            findings.append("· 修复建议：\n  " + "\n  ".join(hints))
    elif warns:
        findings.append("· 编译警告（建议顺手修正）：\n  " + "\n  ".join(warns))
    elif has_gcc:
        findings.append("· gcc -std=c11 语法与警告检查通过（0 错误，0 警告）。")

    pattern_hits = [hint for pattern, hint in CODE_PATTERNS if re.search(pattern, code, re.I)]
    for h in list(dict.fromkeys(pattern_hits))[:4]:
        findings.append(f"· 常见风险提示：{h}")

    if "scanf" in code and "#include <stdio.h>" not in code and "#include<stdio.h>" not in code:
        findings.append("· 使用了 scanf/printf 但顶部缺少 `#include <stdio.h>`。")
    if ("strlen" in code or "strcpy" in code or "strcmp" in code or "strcat" in code) and "string.h" not in code:
        findings.append("· 使用了字符串库函数，记得包含 `#include <string.h>`。")
    if ("sqrt" in code or "fabs" in code or "pow" in code) and "math.h" not in code:
        findings.append("· 使用了数学函数，记得包含 `#include <math.h>`。")
    if ("malloc" in code or "calloc" in code or "realloc" in code or "free" in code) and "stdlib.h" not in code:
        findings.append("· 使用了动态内存函数，记得包含 `#include <stdlib.h>`。")
    if "int main" in code and "return " not in code:
        findings.append("· 建议在 `main` 函数末尾显式加上 `return 0;`。")

    # 结构概述
    features = []
    if re.search(r"\b(for|while|do)\b", code):
        features.append("循环结构")
    if re.search(r"\bif\b|\bswitch\b", code):
        features.append("分支判断")
    if re.search(r"\[[^\]]*\]", code):
        features.append("数组下标")
    if re.search(r"\*[A-Za-z_]", code):
        features.append("指针操作")
    if features:
        findings.append(f"· 代码结构包含：{'、'.join(features)}；建议重点自查循环边界、数组下标范围（0 ~ n-1）和边界输入。")

    return "【代码静态分析】\n" + "\n".join(findings)


def _match_faq(query: str) -> list[str]:
    low = query.lower()
    scored: list[tuple[int, str]] = []
    for keywords, answer_text in FAQ_RULES:
        hits = sum(1 for kw in keywords if kw.lower() in low)
        if hits:
            scored.append((hits, answer_text))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [ans for _, ans in scored[:2]]


def _match_kps(db, query: str, topic: str | None) -> list:
    from ..models import KnowledgePoint
    all_kps = db.query(KnowledgePoint).filter(KnowledgePoint.is_active.is_(True)).all()
    q_text = f"{topic or ''} {query}".strip().lower()
    if not q_text:
        return []

    expanded_terms = set()
    for keys, target in KP_KEYWORD_HINTS:
        if any(k.lower() in q_text for k in keys):
            expanded_terms.add(target.lower())

    scored = []
    for kp in all_kps:
        score = 0
        name_l = (kp.name or "").lower()
        sum_l = (kp.summary or "").lower()
        if topic and topic.lower() in name_l:
            score += 10
        if name_l in q_text:
            score += 8
        for term in expanded_terms:
            if term in name_l:
                score += 6
            elif term in sum_l:
                score += 3
        # 2字词滑窗匹配（如 "指针"、"循环"、"数组"、"结构"、"递归"）
        clean_q = re.sub(r"[^\u4e00-\u9fffa-z0-9_]", "", q_text)
        for i in range(max(0, len(clean_q) - 1)):
            bg = clean_q[i:i + 2]
            if bg in name_l:
                score += 2
        if score > 0:
            scored.append((score, kp))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [kp for _, kp in scored[:2]]


def _split_practice_question(raw_question: str | None) -> tuple[str, str]:
    """拆分 PracticeAiPanel 拼接的「题干 + 用户提问」。"""
    text = (raw_question or "").strip()
    marker = "\n\n用户提问："
    if marker in text:
        ctx, user_q = text.split(marker, 1)
        return ctx.strip(), user_q.strip()
    return "", text


def _local_answer(db, question: str | None, code: str | None,
                  error: str | None, topic: str | None) -> str:
    problem_ctx, user_q = _split_practice_question(question)
    blocks: list[str] = []

    # 1. 错误信息解读
    err_src = error or (user_q if re.search(r"error:|warning:|expected|undeclared|段错误|越界|报错", user_q, re.I) else "")
    if err_src:
        hints = _match_error_hints(err_src)
        blocks.append(
            "【编译 / 运行错误诊断】\n"
            + ("\n".join(f"· {h}" for h in hints)
               if hints else "未命中内置常见报错词条，请重点查看报错信息第一行的行号与符号，检查分号、括号、头文件与变量类型。")
        )

    # 2. 代码分析（实时调用 gcc -fsyntax-only + 常见缺陷扫描）
    if code and code.strip():
        blocks.append(_analyze_code_block(code))

    # 3. 精准 C 语言问答规则匹配（优先针对用户提问本身，而不是被题干噪声带偏）
    faq_hits = _match_faq(user_q or topic or "")
    if not faq_hits and problem_ctx:
        faq_hits = _match_faq(problem_ctx)
    for ans in faq_hits:
        blocks.append(ans)

    # 4. 知识库精准检索（若已经给出了具体代码诊断或命中 FAQ，则仅在明确非泛泛“代码”提问时补充）
    search_text = user_q or problem_ctx
    is_generic_code_q = bool(code and code.strip()) and bool(re.fullmatch(r"[这段当前]*代码有什么问题[？?]?|分析当前代码.*", user_q))
    matched_kps = [] if is_generic_code_q else _match_kps(db, search_text, topic)
    if matched_kps and (not faq_hits or topic):
        for kp in matched_kps[:1 if faq_hits else 2]:
            errors = []
            try:
                errors = json.loads(kp.common_errors_json or "[]")
            except (ValueError, TypeError):
                pass
            syntax_preview = (kp.syntax_md or "").strip().splitlines()[:4]
            parts = [f"【知识点：{kp.name}】", kp.summary]
            if kp.core_concept_md:
                parts.append(f"核心概念：{kp.core_concept_md[:260]}")
            if syntax_preview:
                parts.append("语法参考：\n" + "\n".join(syntax_preview))
            if errors:
                parts.append("常见避坑：" + "；".join(str(e) for e in errors[:2]))
            blocks.append("\n".join(parts))

    # 5. 如果是练习题语境下的提问（比如点击了「梳理本题思路」），补充针对题干的解题引导
    if problem_ctx and ("思路" in user_q or "步骤" in user_q or not blocks):
        kp_hint = matched_kps[0].name if matched_kps else (topic or "对应章节语法")
        blocks.append(
            "【本题解题步骤】\n"
            f"1. 紧扣考点「{kp_hint}」，先明确题目要求读入哪些数据、需要输出什么格式。\n"
            "2. 拆解核心逻辑：先用小样例在纸上走一遍变量变化（特别留意边界值与循环终止条件）。\n"
            "3. 写完后点击「运行」并填入题目示例输入自测输出是否完全一致。"
        )

    if not blocks:
        return (
            "我可以帮你解答 C 语言概念（如指针与数组、sizeof 与 strlen、循环/递归、动态内存、文件操作）、"
            "使用 gcc -std=c11 检查代码语法并分析缺陷，或解读编译报错。\n"
            "建议你直接贴出具体代码片段、报错信息，或提问具体的 C 语言知识点（如「为什么 scanf 要加 &？」）。"
        )
    return "\n\n".join(blocks)


def answer(db, payload) -> dict:
    prompt_parts = []
    if payload.topic:
        prompt_parts.append(f"知识点：{payload.topic}")
    if payload.question:
        prompt_parts.append(f"问题：{payload.question}")
    if payload.code:
        prompt_parts.append(f"代码：\n{payload.code[:3000]}")
    if payload.error:
        prompt_parts.append(f"报错：{payload.error[:1500]}")
    prompt = "\n\n".join(prompt_parts) or "请介绍 C 语言学习要点。"
    try:
        return {"answer": _call_llm(db, prompt), "source": "llm"}
    except Exception:
        return {
            "answer": _local_answer(db, payload.question, payload.code, payload.error, payload.topic),
            "source": "local",
        }


def code_hint(db, payload) -> dict:
    """代码题三级思路提示：只讲方向与关键步骤，绝不输出完整答案代码。"""
    level = int(payload.level)
    qtype = payload.question_type or "编程题"
    difficulty = payload.difficulty or "中等"
    question = (payload.question or "").strip()
    code = (payload.code or "").strip()
    level_name = {1: "方向", 2: "关键步骤", 3: "易错与调试"}[level]

    prompt = (
        f"你是 C 语言编程题的提示助手。题目类型：{qtype}，难度：{difficulty}。\n"
        f"题干：\n{question[:2500]}\n\n"
        f"学生当前代码（可为空）：\n{code[:2500]}\n\n"
        f"请给出第 {level} 级提示（{level_name}）。要求：\n"
        "1. 用中文，不超过 160 字；\n"
        "2. 只讲思路、算法步骤、需要使用的语法或调试方向；\n"
        "3. 严禁给出完整代码、可粘贴的答案片段或直接写出最终输出；\n"
        "4. 不要评价分数，不要给出正确答案文本。"
    )
    try:
        return {"level": level, "title": level_name, "content": _call_llm(db, prompt), "source": "llm"}
    except Exception:
        pass

    base = {
        1: f"这是一道{qtype}（{difficulty}）。先读清输入与输出：确定需要读入哪些变量、最终要输出什么，再决定用顺序、分支还是循环结构。",
        2: "把任务拆成三步：读入数据 → 核心计算（可用 if/for/while 与数组） → 输出结果。先写出变量定义与 scanf/printf，再补中间逻辑。",
        3: "调试优先排查：变量是否初始化、数组是否越界、循环终止条件、scanf 是否加取地址符 &、printf 格式符是否匹配、main 是否返回 int。",
    }[level]
    hints = [base]
    if code:
        errs, warns, _ = _gcc_syntax_diagnose(code)
        if errs:
            hints.append("语法检查发现：" + errs[0])
        elif warns:
            hints.append("警告提示：" + warns[0])
    return {
        "level": level,
        "title": level_name,
        "content": "\n".join(hints),
        "source": "local",
    }


def validate_c_code(code: str) -> str | None:
    if len(code) > 8000:
        return "代码长度不能超过 8000 字符"
    if not re.search(r"\bint\s+main\s*\(", code):
        return "必须包含 int main(...) 入口函数"
    for pattern, label in DANGEROUS_PATTERNS:
        if re.search(pattern, code, re.I):
            return f"出于安全限制，不允许使用{label}"
    return None


def _gcc_run(code: str, stdin: str = "") -> dict | None:
    """使用 gcc 编译并真实执行 C11 代码；执行被策略拦截或环境不支持时返回 None 以回退解释器。"""
    compiler = shutil.which("gcc")
    if not compiler:
        return None
    tmp = tempfile.mkdtemp(prefix="clo_c_")
    try:
        src = Path(tmp) / "main.c"
        exe = Path(tmp) / ("main.exe" if os.name == "nt" else "main")
        src.write_text(code, encoding="utf-8")
        flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
        try:
            compiled = subprocess.run(
                [compiler, "-std=c11", "-O2", "-Wall", str(src), "-o", str(exe)],
                cwd=tmp, capture_output=True, text=True, timeout=12,
                errors="replace", creationflags=flags,
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "stage": "compile", "message": "编译超时（12 秒），请检查代码复杂度"}
        compile_log = (compiled.stderr or "")
        compile_log = compile_log.replace(tmp + os.sep, "").replace(tmp + "/", "")[:2000]
        if compiled.returncode != 0 or not exe.exists():
            return {
                "ok": False, "stage": "compile", "stdout": "",
                "message": compile_log or "编译失败",
                "compile_check": compile_log or "编译失败",
                "engine": "gcc-c11",
            }

        def _limits():
            try:
                import resource
                resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
                resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
                resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))
            except Exception:
                pass

        try:
            proc = subprocess.run(
                [str(exe)], input=(stdin or ""), capture_output=True, text=True,
                timeout=5, errors="replace", cwd=tmp,
                preexec_fn=_limits if os.name != "nt" else None,
                creationflags=flags,
            )
        except subprocess.TimeoutExpired as exc:
            partial = exc.stdout or ""
            if isinstance(partial, bytes):
                partial = partial.decode("utf-8", "replace")
            return {
                "ok": False, "stage": "runtime", "stdout": partial[:4000],
                "exit_code": -1, "message": "运行超时（5 秒），请检查是否存在死循环或输入等待",
                "compile_check": compile_log.strip() or "通过 gcc -std=c11 编译",
                "engine": "gcc-c11",
            }
        stdout = (proc.stdout or "")[:4000]
        stderr = (proc.stderr or "")[:2000]
        rc = proc.returncode
        ok = rc == 0
        message = ""
        if not ok:
            sig = abs(rc) if rc < 0 else (rc - 128 if rc > 128 else 0)
            hints = {
                8: "浮点异常：检查除以零",
                6: "程序异常中止（Abort）：检查断言或内存错误",
                11: "段错误（Segmentation Fault）：检查数组越界、空指针解引用及 scanf 是否漏写 &",
                24: "CPU 时间超限：检查死循环",
                25: "输出超限：程序产生了过多输出",
            }
            if sig in hints:
                message = hints[sig]
            elif rc != 0:
                message = f"程序退出码 {rc}"
            if stderr.strip():
                message = (message + "\n" + stderr.strip()) if message else stderr.strip()
        return {
            "ok": ok, "stage": "runtime", "stdout": stdout, "exit_code": rc,
            "message": message,
            "compile_check": compile_log.strip() or "通过 gcc -std=c11 编译",
            "engine": "gcc-c11",
        }
    except (OSError, subprocess.SubprocessError):
        return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_c(code: str, stdin: str = "") -> dict:
    """安全执行：静态拦截 → gcc C11 编译并真实运行（支持 stdin）→ 受限解释器兜底。
    每次请求使用独立临时目录，无共享进程状态，可并发执行；生产环境建议容器隔离。"""
    problem = validate_c_code(code)
    if problem:
        return {"ok": False, "stage": "validation", "message": problem}
    compiled = _gcc_run(code, stdin)
    if compiled is not None:
        return compiled

    result = run_source(code, stdin)
    payload = {
        "ok": result["ok"],
        "stage": "runtime",
        "stdout": result.get("stdout", ""),
        "exit_code": result.get("exit_code", -1),
        "compile_check": "当前环境无法执行 gcc 编译产物，已由内置受限解释器执行",
        "engine": "restricted-interpreter",
        "limitation": "支持变量、数组、指针、函数、分支与循环及 printf/scanf/strlen/sizeof；不支持结构体、文件 IO、多线程等完整 C11 特性",
    }
    if not result["ok"]:
        payload["message"] = result.get("error", "执行失败")
    return payload
