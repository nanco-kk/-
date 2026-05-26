"""
原文分段
--------
将用户粘贴的纯文本按空行拆分为段落列表，供逐段润色使用。
"""

from __future__ import annotations

import re


def split_paragraphs(text: str) -> list[str]:
    """
    按双换行分段；块内多行短句合并为一行，长行保留换行。
    """
    text = text.strip()
    if not text:
        return []

    blocks = re.split(r"\n\s*\n", text)
    paragraphs: list[str] = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) == 1:
            paragraphs.append(lines[0])
        else:
            merged = (
                " ".join(lines)
                if all(len(ln) < 120 for ln in lines)
                else "\n".join(lines)
            )
            paragraphs.append(merged)
    return paragraphs
