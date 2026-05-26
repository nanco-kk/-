"""
排版输出格式化
--------------
预览：diff 高亮 → 全文加粗/括号解析；多种 layout；导出 Markdown。
"""

from __future__ import annotations

import re
from typing import Any

from difflib import SequenceMatcher

from diff_highlighter import _escape
from rich_text import apply_inline_styles, strip_emphasis_markers
from style_themes import PRESET_CLASS, THEME_CSS


def build_export_markdown(
    structure: dict[str, Any],
    image_url_map: dict[str, str],
) -> str:
    """
    基础 Markdown（备用导出）。
    """
    lines: list[str] = [f"# {structure['title']}", ""]
    if structure.get("subtitle"):
        lines.append(f"*{structure['subtitle']}*")
        lines.append("")

    img_i = 0
    for item in structure["paragraphs"]:
        if item.get("section_heading"):
            lines.extend([f"## {item['section_heading']}", ""])
        if item.get("tagline"):
            lines.append(f"_{item['tagline']}_")
            lines.append("")
        if item.get("pull_quote"):
            lines.extend([f"> {strip_emphasis_markers(item['pull_quote'])}", ""])

        lead, body = _body_text_for_item(item)
        if lead:
            lines.append(f"*{strip_emphasis_markers(lead)}*")
            lines.append("")
        lines.append(strip_emphasis_markers(body))
        lines.append("")

        if item.get("add_image_after") and item.get("image_prompt"):
            url = image_url_map.get(item["image_prompt"], "")
            if url:
                img_i += 1
                lines.append(f"![配图{img_i}]({url})")
                lines.append("")

    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines).strip()) + "\n"


def _body_text_for_item(item: dict[str, Any]) -> tuple[str | None, str]:
    """导出/预览用正文（处理 lead 布局）。"""
    polished = item["polished"].strip()
    if polished.startswith("| "):
        polished = polished[2:].strip()
    elif polished.startswith("|"):
        polished = polished[1:].strip()
    layout = item.get("layout") or "default"
    if layout == "lead":
        return _split_lead(polished)
    return None, polished


def _expand_ranges_for_markup(polished: str, ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """若修改区间与 **加粗** 相交，则扩展至完整加粗片段。"""
    if not ranges:
        return ranges
    bold_spans = [(m.start(), m.end()) for m in re.finditer(r"\*\*[^*]+?\*\*", polished)]
    expanded: list[tuple[int, int]] = []
    for j1, j2 in ranges:
        for bs, be in bold_spans:
            if be > j1 and bs < j2:
                j1, j2 = min(j1, bs), max(j2, be)
        expanded.append((j1, j2))
    return _merge_ranges(expanded)


def _merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not ranges:
        return []
    ranges = sorted(ranges)
    merged = [ranges[0]]
    for start, end in ranges[1:]:
        if start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _render_body_html(original: str, polished: str) -> str:
    """
    全文解析 ** / 括号；润色处按「连续修改区间」高亮，避免切碎加粗。
    """
    if not polished:
        return ""
    if not original or original == polished:
        return apply_inline_styles(_escape(polished))

    matcher = SequenceMatcher(None, original, polished)
    edit_ranges: list[tuple[int, int]] = []
    for tag, _i1, _i2, j1, j2 in matcher.get_opcodes():
        if tag in ("replace", "insert") and j2 > j1:
            edit_ranges.append((j1, j2))

    if not edit_ranges:
        return apply_inline_styles(_escape(polished))

    merged = _expand_ranges_for_markup(polished, edit_ranges)
    parts: list[str] = []
    prev = 0
    for j1, j2 in merged:
        if prev < j1:
            parts.append(apply_inline_styles(_escape(polished[prev:j1])))
        parts.append(
            f'<span class="text-edit">{apply_inline_styles(_escape(polished[j1:j2]))}</span>'
        )
        prev = j2
    if prev < len(polished):
        parts.append(apply_inline_styles(_escape(polished[prev:])))
    return "".join(parts)


def _split_lead(polished: str) -> tuple[str | None, str]:
    """layout=lead 时 polished 可为 `导语｜正文`。"""
    for sep in ("｜", "|", " · ", " — ", "——"):
        if sep in polished:
            a, b = polished.split(sep, 1)
            if len(a) < 80 and len(b) > 10:
                return a.strip(), b.strip()
    return None, polished


def _render_paragraph_body(
    item: dict[str, Any],
    original: str,
) -> str:
    polished = item["polished"]
    layout = item.get("layout") or "default"

    if layout == "lead":
        lead, body = _split_lead(polished)
        parts: list[str] = []
        if lead:
            parts.append(f'<p class="para-lead">{apply_inline_styles(_escape(lead))}</p>')
        parts.append(f"<p>{_render_body_html(original, body)}</p>")
        inner = "".join(parts)
    else:
        inner = f"<p>{_render_body_html(original, polished)}</p>"

    if layout == "center":
        return f'<div class="para-center">{inner}</div>'
    if layout == "inset":
        return f'<div class="para-inset">{inner}</div>'
    return inner


def build_preview_html(
    structure: dict[str, Any],
    image_url_map: dict[str, str],
    original_paragraphs: list[str],
    style_preset: str = "文艺",
) -> str:
    parts: list[str] = [
        f'<h1 class="article-main-title">{_esc(structure["title"])}</h1>'
    ]

    if structure.get("subtitle"):
        parts.append(
            f'<p class="article-subtitle">{apply_inline_styles(_escape(structure["subtitle"]))}</p>'
        )

    for item in structure["paragraphs"]:
        idx = item["source_index"]
        original = original_paragraphs[idx] if idx < len(original_paragraphs) else ""

        if item.get("tagline"):
            parts.append(
                f'<p class="para-tagline">{_esc(item["tagline"])}</p>'
            )

        if item.get("section_heading"):
            parts.append(f'<h2>{_esc(item["section_heading"])}</h2>')

        if item.get("pull_quote"):
            q = apply_inline_styles(_escape(item["pull_quote"]))
            parts.append(f'<blockquote class="pull-quote">{q}</blockquote>')

        parts.append(_render_paragraph_body(item, original))

        if item.get("add_image_after") and item.get("image_prompt"):
            url = image_url_map.get(item["image_prompt"])
            if url:
                parts.append(
                    f'<figure class="art-figure"><img src="{_esc(url)}" alt="" />'
                    f'<figcaption>{_esc(item["image_prompt"][:50])}</figcaption></figure>'
                )

        if item.get("layout") == "divider":
            parts.append('<hr class="art-divider" />')

    preset_cls = PRESET_CLASS.get(style_preset, "preset-wenyi")
    return f'<div class="wechat-article {preset_cls}">' + "".join(parts) + "</div>"


def extract_title(structure: dict[str, Any], fallback: str = "未命名文章") -> str:
    return str(structure.get("title") or fallback).strip() or fallback


def _esc(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def get_preview_css(style_preset: str = "文艺") -> str:
    theme = THEME_CSS.get(style_preset, THEME_CSS["文艺"])
    return f"""
<style>
.wechat-article {{
    font-size: 15px;
    line-height: 2;
    max-width: 640px;
    margin: 0 auto;
    padding: 12px 28px 28px;
    letter-spacing: 0.03em;
}}
.wechat-article h1, .wechat-article .article-main-title {{
    margin: 0 auto 0.6em;
    line-height: 1.55;
}}
.wechat-article .article-subtitle {{
    text-align: center;
    margin: 0 0 1.8em;
}}
.wechat-article h2 {{
    margin: 2em 0 0.9em;
}}
.wechat-article .para-tagline {{
    display: none;
}}
.wechat-article p {{
    margin: 0 0 1.15em;
    text-align: justify;
    word-break: break-word;
}}
.wechat-article .para-lead {{
    font-size: 0.92em;
    color: #777;
    font-style: italic;
    text-align: center;
    margin-bottom: 0.8em;
    line-height: 1.85;
}}
.wechat-article .para-inset {{
    background: #faf7f2;
    border-radius: 10px;
    padding: 18px 20px;
    margin: 1.2em 0;
    border: 1px solid #ebe4da;
}}
.wechat-article .para-inset p {{ margin-bottom: 0.6em; }}
.wechat-article .para-center {{
    text-align: center;
    margin: 1.5em 0;
    padding: 0 12px;
}}
.wechat-article .para-center p {{
    text-align: center;
    font-size: 1.05em;
    letter-spacing: 0.06em;
}}
.wechat-article blockquote, .wechat-article .pull-quote {{
    margin: 1.4em 0;
    padding: 14px 20px;
}}
.wechat-article .paren-note {{
    font-size: 0.8em;
    font-style: italic;
    font-weight: 400;
}}
.wechat-article strong.emph-strong, .wechat-article .emph-strong {{
    font-weight: 700 !important;
}}
.wechat-article .emph-soft {{
    font-style: italic;
    color: #555;
}}
.wechat-article .emph-book {{
    font-style: italic;
    color: #444;
}}
.wechat-article .text-edit {{
    padding: 0 2px;
}}
.wechat-article .art-figure {{
    margin: 1.6em 0;
    text-align: center;
}}
.wechat-article .art-figure img {{
    display: block;
    width: 100%;
    border-radius: 8px;
    margin: 0 auto;
}}
.wechat-article .art-figure figcaption {{
    font-size: 0.78em;
    color: #aaa;
    margin-top: 8px;
    font-style: italic;
}}
.wechat-article hr.art-divider {{
    border: none;
    border-top: 1px solid #e5ddd2;
    margin: 2.2em 0;
}}
.preview-legend {{
    font-size: 0.82rem;
    color: #999;
    margin-bottom: 10px;
}}
.preview-legend .mark {{
    background: linear-gradient(180deg, transparent 62%, #fff3cd 62%);
    border-bottom: 2px solid #e6b422;
    padding: 0 4px;
}}
{theme}
</style>
"""
