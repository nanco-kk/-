"""
修改高亮
--------
对比原文与润色后文本，用 HTML span 标记有改动的字词（预览区黄色底纹）。
"""

from __future__ import annotations

from difflib import SequenceMatcher


def highlight_edits(original: str, polished: str) -> str:
    """
    字符级 diff：未改动部分原样输出，新增/替换部分包裹 <span class="text-edit">。
    """
    if not polished:
        return ""
    if not original or original == polished:
        return _escape(polished)

    matcher = SequenceMatcher(None, original, polished)
    parts: list[str] = []
    for tag, _i1, _i2, j1, j2 in matcher.get_opcodes():
        chunk = polished[j1:j2]
        if not chunk:
            continue
        if tag == "equal":
            parts.append(_escape(chunk))
        elif tag in ("replace", "insert"):
            parts.append(f'<span class="text-edit">{_escape(chunk)}</span>')
    return "".join(parts)


def strip_highlight_html(html: str) -> str:
    """移除高亮 span 标签（导出 plain 文本时用）。"""
    import re

    return re.sub(r"</?span[^>]*>", "", html)


def _escape(text: str) -> str:
    """HTML 转义。"""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
