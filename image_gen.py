"""
配图生成
--------
DeepSeek 不提供文生图；若配置了 IMAGE_API_KEY 则调用 OpenAI 兼容接口，否则使用占位图。
"""

from __future__ import annotations

import hashlib
import re
from urllib.parse import quote

import httpx

from config import settings

# 旧版 Markdown 注释配图标记（兼容保留）
IMAGE_MARKER_RE = re.compile(
    r"<!--\s*IMAGE:\s*(.+?)\s*-->",
    re.IGNORECASE | re.DOTALL,
)


class ImageGenError(Exception):
    """配图 API 调用失败。"""


def extract_image_prompts(text: str) -> list[str]:
    """从文本中提取 <!-- IMAGE: ... --> 标记。"""
    return [m.group(1).strip() for m in IMAGE_MARKER_RE.finditer(text)]


def generate_image_url(prompt: str) -> str:
    """根据描述生成图片 URL；失败时降级为占位图。"""
    if settings.image_configured:
        try:
            return _generate_dalle_image(prompt)
        except ImageGenError:
            pass
    return _placeholder_url(prompt)


def _generate_dalle_image(prompt: str) -> str:
    """调用 OpenAI 兼容 images/generations 接口。"""
    url = f"{settings.image_base_url}/images/generations"
    headers = {
        "Authorization": f"Bearer {settings.image_api_key}",
        "Content-Type": "application/json",
    }
    style_prompt = (
        f"文艺插画风格，柔和色调，适合微信公众号文章配图，画面意境：{prompt}。"
        "无文字、无水印、无字母。"
    )
    payload = {
        "model": settings.image_model,
        "prompt": style_prompt,
        "n": 1,
        "size": "1024x1024",
    }

    with httpx.Client(timeout=180.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        if resp.status_code >= 400:
            raise ImageGenError(resp.text[:300])
        data = resp.json()

    try:
        return data["data"][0]["url"]
    except (KeyError, IndexError, TypeError) as e:
        raise ImageGenError("图片 API 返回格式异常") from e


def _placeholder_url(prompt: str) -> str:
    """占位图：根据 prompt 哈希生成稳定的 picsum 图片。"""
    seed = hashlib.md5(prompt.encode()).hexdigest()[:8]
    label = quote(prompt[:40])
    return f"https://picsum.photos/seed/{seed}/900/600?text={label}"


def replace_image_markers(
    text: str, url_map: dict[str, str] | None = None
) -> tuple[str, list[dict]]:
    """将 <!-- IMAGE: ... --> 替换为 Markdown 图片语法。"""
    url_map = url_map or {}
    records: list[dict] = []

    def replacer(match: re.Match) -> str:
        prompt = match.group(1).strip()
        if prompt not in url_map:
            url_map[prompt] = generate_image_url(prompt)
        url = url_map[prompt]
        records.append({"prompt": prompt, "url": url})
        return f"\n\n![{prompt[:60]}]({url})\n\n"

    processed = IMAGE_MARKER_RE.sub(replacer, text)
    return processed, records
