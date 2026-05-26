"""
模型响应 JSON 解析
------------------
提取 JSON、校验段落，并规范化 layout / 加粗等字段。
"""

from __future__ import annotations

import json
import re
from typing import Any

from rich_text import normalize_llm_markup

VALID_LAYOUTS = {"default", "inset", "center", "lead", "divider"}


class ParseError(Exception):
    pass


def extract_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            text = text[start : end + 1]

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ParseError(f"JSON 解析失败: {e}") from e

    if not isinstance(data, dict):
        raise ParseError("返回结果必须是 JSON 对象")
    return data


def validate_structure(data: dict[str, Any], expected_count: int) -> dict[str, Any]:
    paragraphs = data.get("paragraphs")
    if not isinstance(paragraphs, list):
        raise ParseError("缺少 paragraphs 数组")

    if len(paragraphs) != expected_count:
        raise ParseError(
            f"段落数量不匹配：原文 {expected_count} 段，模型返回 {len(paragraphs)} 段"
        )

    title = str(data.get("title") or "").strip() or "未命名文章"
    subtitle = str(data.get("subtitle") or "").strip() or None
    normalized: list[dict[str, Any]] = []

    for i, item in enumerate(paragraphs):
        if not isinstance(item, dict):
            raise ParseError(f"paragraphs[{i}] 格式错误")

        polished = normalize_llm_markup(str(item.get("polished") or "").strip())
        if not polished:
            raise ParseError(f"paragraphs[{i}] 的 polished 不能为空")

        heading = item.get("section_heading")
        heading = str(heading).strip() if heading else None
        if heading and _is_truncated_from(polished, heading):
            heading = None

        quote = item.get("pull_quote")
        quote = normalize_llm_markup(str(quote).strip()) if quote else None
        if quote and quote not in polished:
            quote = None

        layout = str(item.get("layout") or "default").strip().lower()
        if layout not in VALID_LAYOUTS:
            layout = "default"

        tagline = str(item.get("tagline") or "").strip() or None

        normalized.append(
            {
                "source_index": i,
                "polished": polished,
                "section_heading": heading,
                "pull_quote": quote,
                "layout": layout,
                "tagline": tagline,
                "add_image_after": bool(item.get("add_image_after")),
                "image_prompt": str(item.get("image_prompt") or "").strip() or None,
            }
        )

    _cap_decorations(normalized, expected_count)

    return {"title": title, "subtitle": subtitle, "paragraphs": normalized}


def _cap_decorations(paragraphs: list[dict[str, Any]], paragraph_count: int) -> None:
    """限制小标题、引用、段前标签数量，避免版面过碎。"""
    max_headings = 3 if paragraph_count > 8 else 2
    max_quotes = 2
    heading_used = 0
    quote_used = 0

    for item in paragraphs:
        item["tagline"] = None

        if item.get("section_heading"):
            if heading_used >= max_headings:
                item["section_heading"] = None
            else:
                heading_used += 1

        if item.get("pull_quote"):
            if quote_used >= max_quotes:
                item["pull_quote"] = None
            else:
                quote_used += 1


def _is_truncated_from(body: str, heading: str) -> bool:
    if not heading or len(heading) < 4:
        return True
    if heading in body and len(heading) > len(body) * 0.6:
        return True
    if body.startswith(heading.rstrip("….")):
        return True
    return False
