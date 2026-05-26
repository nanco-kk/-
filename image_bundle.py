"""
配图打包下载
------------
将文章配图打成 ZIP，供微信公众平台上传替换。
"""

from __future__ import annotations

import io
import re
import zipfile
from typing import Any

import httpx


def _ext_from_response(url: str, content_type: str | None) -> str:
    if content_type:
        ct = content_type.lower().split(";")[0].strip()
        if "png" in ct:
            return ".png"
        if "jpeg" in ct or "jpg" in ct:
            return ".jpg"
        if "webp" in ct:
            return ".webp"
        if "gif" in ct:
            return ".gif"
    m = re.search(r"\.(png|jpe?g|webp|gif)(?:\?|$)", url, re.I)
    if m:
        ext = m.group(1).lower()
        return ".jpg" if ext == "jpeg" else f".{ext}"
    return ".jpg"


def build_images_zip(image_records: list[dict[str, Any]], timeout: float = 45.0) -> bytes:
    """
    下载全部配图并打包为 ZIP。单张失败时写入 url 文本备用。
    """
    buf = io.BytesIO()
    seen_urls: set[str] = set()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        idx = 0
        for rec in image_records:
            url = (rec.get("url") or "").strip()
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            idx += 1
            prompt = (rec.get("prompt") or f"image_{idx}")[:40]
            safe_hint = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", prompt)[:20] or "img"
            try:
                with httpx.Client(timeout=timeout, follow_redirects=True) as client:
                    resp = client.get(url)
                    resp.raise_for_status()
                ext = _ext_from_response(url, resp.headers.get("content-type"))
                zf.writestr(f"{idx:02d}_{safe_hint}{ext}", resp.content)
            except Exception:
                zf.writestr(
                    f"{idx:02d}_{safe_hint}_链接.txt",
                    f"{url}\n\n说明：自动下载失败，请用浏览器打开链接后另存为图片。\n",
                    compress_type=zipfile.ZIP_DEFLATED,
                )
        if idx == 0:
            zf.writestr("说明.txt", "本篇未生成配图。\n")
    return buf.getvalue()
