"""
富文本渲染
----------
将 Markdown 加粗、括号旁注、书名号等转为 HTML（在完整段落上处理，避免被 diff 切碎）。
"""

from __future__ import annotations

import re

# 加粗：**text** 或 __text__（非贪婪，可多次匹配）
_BOLD_STAR = re.compile(r"\*\*([^*]+?)\*\*")
_BOLD_UNDER = re.compile(r"__([^_]+?)__")

# 合并为单一正则，避免重复包裹
_PAREN_ALL = re.compile(
    r"（[^（）]*）|"  # 全角
    r"\([^()]*\)|"  # 半角
    r"（[^)]*）|"  # 混排
    r"\([^）]*\)|"  # 混排
    r"〔[^〕]*〕|"  # 方括号
    r"【[^】]*】"
)

# 书名号/引号：作次要强调（非括号旁注）
_QUOTE_EMPH = [
    (re.compile(r"「([^」]+)」"), r'<em class="emph-soft">「\1」</em>'),
    (re.compile(r"『([^』]+)』"), r'<em class="emph-soft">『\1』</em>'),
    (re.compile(r"《([^》]+)》"), r'<em class="emph-book">《\1》</em>'),
]


def _apply_parens(text: str) -> str:
    if "<" in text:
        parts = re.split(r"(<[^>]+>)", text)
        return "".join(_apply_parens(p) if not p.startswith("<") else p for p in parts)

    return _PAREN_ALL.sub(
        lambda m: f'<span class="paren-note">{m.group(0)}</span>', text
    )


def _apply_bold(text: str) -> str:
    """将 ** / __ 转为加粗 HTML。"""
    prev = None
    while prev != text:
        prev = text
        text = _BOLD_STAR.sub(r'<strong class="emph-strong">\1</strong>', text)
        text = _BOLD_UNDER.sub(r'<strong class="emph-strong">\1</strong>', text)
    return text


def apply_inline_styles(fragment: str) -> str:
    """对纯文本（已转义）应用样式。顺序：加粗 → 书名号 → 括号。"""
    text = _apply_bold(fragment)
    for pat, repl in _QUOTE_EMPH:
        text = pat.sub(repl, text)
    text = _apply_parens(text)
    return text


def apply_inline_styles_to_html(html: str) -> str:
    """仅处理 HTML 标签外的文本节点（用于 diff 高亮后再统一加粗/括号）。"""
    parts = re.split(r"(<[^>]+>)", html)
    out: list[str] = []
    for part in parts:
        if part.startswith("<"):
            out.append(part)
        else:
            out.append(apply_inline_styles(part))
    return "".join(out)


def strip_emphasis_markers(text: str) -> str:
    """导出 Markdown 时去掉 ** / __ 标记，保留括号与正文。"""
    text = _BOLD_STAR.sub(r"\1", text)
    text = _BOLD_UNDER.sub(r"\1", text)
    return text


def normalize_llm_markup(text: str) -> str:
    """修正模型偶发的加粗/括号格式问题。"""
    # 全角星号变半角
    text = text.replace("＊＊", "**")
    # 去除 ** 内侧多余空格
    text = re.sub(r"\*\*\s+", "**", text)
    text = re.sub(r"\s+\*\*", "**", text)
    return text
