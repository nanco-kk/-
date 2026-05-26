"""
文章排版流水线
--------------
原文分段 → DeepSeek 极轻润色 → JSON 解析 → 配图 → 输出。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from article_parser import split_paragraphs
from formatter import build_export_markdown, build_preview_html, extract_title
from wechat_export import build_wechat_html_document
from image_gen import generate_image_url
from json_parser import ParseError, extract_json, validate_structure
from llm_client import LLMError, chat_completion
from prompts import RETRY_HINT, SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from style_themes import build_style_prompt


@dataclass
class ProcessResult:
    markdown: str
    export_html: str
    preview_html: str
    title: str
    structure: dict[str, Any]
    original_paragraphs: list[str]
    style_preset: str = "文艺"
    image_records: list[dict] = field(default_factory=list)
    image_url_cache: dict[str, str] = field(default_factory=dict)


def _format_numbered_paragraphs(paragraphs: list[str]) -> str:
    return "\n\n".join(f"[段落 {i}]\n{p}" for i, p in enumerate(paragraphs))


def _collect_images(
    structure: dict[str, Any],
    cache: dict[str, str],
) -> tuple[dict[str, str], list[dict]]:
    records: list[dict] = []
    for item in structure["paragraphs"]:
        if not item.get("add_image_after"):
            continue
        prompt = item.get("image_prompt")
        if not prompt:
            continue
        if prompt not in cache:
            cache[prompt] = generate_image_url(prompt)
        records.append({"prompt": prompt, "url": cache[prompt]})
    return cache, records


def process_article(
    article: str,
    *,
    is_retry: bool = False,
    image_url_cache: dict[str, str] | None = None,
    style_preset: str = "文艺",
    style_custom: str = "",
) -> ProcessResult:
    if not article.strip():
        raise ValueError("文章内容不能为空")

    original_paragraphs = split_paragraphs(article)
    if not original_paragraphs:
        raise ValueError("文章内容不能为空")

    count = len(original_paragraphs)
    style_instruction = build_style_prompt(style_preset, style_custom)
    user_prompt = USER_PROMPT_TEMPLATE.format(
        count=count,
        last_index=count - 1,
        style_instruction=style_instruction,
        numbered_paragraphs=_format_numbered_paragraphs(original_paragraphs),
    )
    if is_retry:
        user_prompt = f"{RETRY_HINT}\n\n{user_prompt}"

    raw = chat_completion(SYSTEM_PROMPT, user_prompt)

    data = None
    last_error: ParseError | None = None
    for attempt in range(2):
        try:
            data = validate_structure(extract_json(raw), count)
            break
        except ParseError as e:
            last_error = e
            if attempt == 0:
                raw = chat_completion(
                    SYSTEM_PROMPT,
                    user_prompt
                    + f"\n\n上次输出有误：{e}。请严格输出合法 JSON，paragraphs 必须 {count} 条。",
                )
    if data is None:
        raise LLMError(f"排版结果解析失败: {last_error}") from last_error

    cache = dict(image_url_cache or {})
    cache, records = _collect_images(data, cache)

    return ProcessResult(
        markdown=build_export_markdown(data, cache),
        export_html=build_wechat_html_document(data, cache, style_preset=style_preset),
        preview_html=build_preview_html(
            data, cache, original_paragraphs, style_preset=style_preset
        ),
        title=extract_title(data),
        structure=data,
        original_paragraphs=original_paragraphs,
        style_preset=style_preset,
        image_records=records,
        image_url_cache=cache,
    )


def local_demo_process(
    article: str,
    *,
    style_preset: str = "文艺",
    style_custom: str = "",
) -> ProcessResult:
    original_paragraphs = split_paragraphs(article)
    if not original_paragraphs:
        raise ValueError("文章内容不能为空")

    paragraphs: list[dict[str, Any]] = []
    for i, para in enumerate(original_paragraphs):
        polished = para.replace("  ", " ").strip() if i == 0 else para
        paragraphs.append(
            {
                "source_index": i,
                "polished": polished,
                "section_heading": (
                    "节选" if i == len(original_paragraphs) // 2 and len(original_paragraphs) > 3
                    else None
                ),
                "pull_quote": None,
                "layout": "inset" if i % 5 == 2 else ("center" if i % 7 == 4 else "default"),
                "tagline": None,
                "add_image_after": i in {1, max(1, len(original_paragraphs) // 2)},
                "image_prompt": (
                    f"{style_preset}风格插画，{para[:24]}"
                    if i in {1, max(1, len(original_paragraphs) // 2)}
                    else None
                ),
            }
        )

    data = {"title": original_paragraphs[0][:20], "paragraphs": paragraphs}
    cache: dict[str, str] = {}
    cache, records = _collect_images(data, cache)
    return ProcessResult(
        markdown=build_export_markdown(data, cache),
        export_html=build_wechat_html_document(data, cache, style_preset=style_preset),
        preview_html=build_preview_html(
            data, cache, original_paragraphs, style_preset=style_preset
        ),
        title=extract_title(data),
        structure=data,
        original_paragraphs=original_paragraphs,
        style_preset=style_preset,
        image_records=records,
        image_url_cache=cache,
    )
