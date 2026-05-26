"""
微信公众平台导出
----------------
完整内联样式 HTML，粘贴到 mp.weixin.qq.com 图文编辑器可保留预览效果。
"""

from __future__ import annotations

import re
from typing import Any

from export_themes import WECHAT_THEMES, get_theme_markup
from formatter import _body_text_for_item, _esc
from rich_text import _BOLD_STAR, _BOLD_UNDER, _PAREN_ALL, normalize_llm_markup


def _theme(style: str) -> dict[str, str]:
    return WECHAT_THEMES.get(style, WECHAT_THEMES["文艺"])


def _inline_markup(text: str, style_preset: str = "文艺") -> str:
    m = get_theme_markup(style_preset)
    text = _esc(normalize_llm_markup(text))
    prev = None
    while prev != text:
        prev = text
        text = _BOLD_STAR.sub(rf'<strong style="{m["bold"]}">\1</strong>', text)
        text = _BOLD_UNDER.sub(rf'<strong style="{m["bold"]}">\1</strong>', text)
    text = re.sub(r"「([^」]+)」", rf'<em style="{m["emph"]}">「\1」</em>', text)
    text = re.sub(r"『([^』]+)』", rf'<em style="{m["emph"]}">『\1』</em>', text)
    text = _PAREN_ALL.sub(rf'<span style="{m["paren"]}">\g<0></span>', text)
    return text


def _title_align(style_preset: str) -> str:
    if style_preset in ("质感", "简约"):
        return "left"
    return "center"


def build_wechat_html(
    structure: dict[str, Any],
    image_url_map: dict[str, str],
    style_preset: str = "文艺",
) -> str:
    t = _theme(style_preset)
    align = _title_align(style_preset)
    parts: list[str] = [
        f'<div style="{t["wrap"]}">',
        f'<p style="text-align:{align};margin:0 0 8px;">'
        f'<span style="{t["h1"]}">{_esc(structure["title"])}</span></p>',
    ]
    if structure.get("subtitle"):
        parts.append(
            f'<p style="{t["subtitle"]}">'
            f'{_inline_markup(structure["subtitle"], style_preset)}</p>'
        )

    img_index = 0
    for item in structure["paragraphs"]:
        if item.get("tagline"):
            parts.append(
                f'<p style="{t["tagline"]}">{_esc(item["tagline"])}</p>'
            )
        if item.get("section_heading"):
            h2_align = "left"
            parts.append(
                f'<p style="text-align:{h2_align};margin:0;">'
                f'<span style="{t["h2"]}">{_esc(item["section_heading"])}</span></p>'
            )
        if item.get("pull_quote"):
            parts.append(
                f'<blockquote style="{t["quote"]}">'
                f'{_inline_markup(item["pull_quote"], style_preset)}</blockquote>'
            )

        lead, body = _body_text_for_item(item)
        layout = item.get("layout") or "default"
        inner: list[str] = []
        if lead:
            inner.append(
                f'<p style="{t["lead"]}">{_inline_markup(lead, style_preset)}</p>'
            )
        inner.append(f'<p style="{t["p"]}">{_inline_markup(body, style_preset)}</p>')
        block = "".join(inner)
        if layout == "center":
            block = f'<div style="{t["center"]}">{block}</div>'
        elif layout == "inset":
            block = f'<div style="{t["inset"]}">{block}</div>'
        parts.append(block)

        if item.get("add_image_after") and item.get("image_prompt"):
            url = image_url_map.get(item["image_prompt"], "")
            if url:
                img_index += 1
                parts.append(
                    f'<p style="{t["img_wrap"]}">'
                    f'<img src="{_esc(url)}" alt="配图{img_index}" style="{t["img"]}" />'
                    f"</p>"
                )

    parts.append("</div>")
    return "\n".join(parts)


def build_wechat_html_document(
    structure: dict[str, Any],
    image_url_map: dict[str, str],
    style_preset: str = "文艺",
) -> str:
    body = build_wechat_html(structure, image_url_map, style_preset)
    title = _esc(structure.get("title", "文章"))
    return (
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
        f"<title>{title}</title></head>"
        '<body style="margin:20px;background:#fff;">'
        f"{body}</body></html>"
    )
