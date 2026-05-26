"""
导出主题尺寸与内联样式
----------------------
微信公众平台粘贴用；五种风格版式差异明显。
"""

from __future__ import annotations

SIDE_PADDING = "28px"
CONTENT_MAX = "640px"


def _px(n: int) -> str:
    return f"{max(11, n - 1)}px"


# 各风格内联标记色（加粗 / 括号 / 引号）
THEME_MARKUP: dict[str, dict[str, str]] = {
    "文艺": {
        "bold": "font-weight:700;color:#1b4332;",
        "paren": f"font-size:{_px(13)};color:#a8a29e;font-style:italic;",
        "emph": "font-style:italic;color:#6b7280;",
    },
    "质感": {
        "bold": "font-weight:700;color:#6b5344;",
        "paren": f"font-size:{_px(13)};color:#9a8b7a;font-style:italic;",
        "emph": "font-style:italic;color:#8b7355;",
    },
    "简约": {
        "bold": "font-weight:700;color:#000000;",
        "paren": f"font-size:{_px(13)};color:#888888;",
        "emph": "font-style:normal;color:#555555;",
    },
    "清新": {
        "bold": "font-weight:700;color:#1b4332;",
        "paren": f"font-size:{_px(13)};color:#74a88a;font-style:italic;",
        "emph": "font-style:italic;color:#40916c;",
    },
    "可爱": {
        "bold": "font-weight:700;color:#d4567a;",
        "paren": f"font-size:{_px(13)};color:#e88aa3;font-style:italic;",
        "emph": "font-style:italic;color:#b84d68;",
    },
}


WECHAT_THEMES: dict[str, dict[str, str]] = {
    "文艺": {
        "wrap": (
            f"font-family:'Songti SC','Noto Serif SC',Georgia,serif;"
            f"color:#3a3a3a;line-height:2;letter-spacing:0.03em;"
            f"padding:0 {SIDE_PADDING};max-width:{CONTENT_MAX};margin:0 auto;background:#fff;"
        ),
        "h1": (
            f"font-size:{_px(24)};font-weight:600;text-align:center;"
            f"color:#1b4332;letter-spacing:0.18em;margin:0 0 12px;"
        ),
        "subtitle": (
            f"text-align:center;font-size:{_px(15)};color:#9ca3af;"
            f"font-style:italic;margin:0 0 32px;"
        ),
        "h2": (
            f"font-size:{_px(17)};font-weight:600;color:#1a1a1a;text-align:left;"
            f"border-left:4px solid #52b788;padding:4px 0 4px 14px;"
            f"margin:32px 0 16px;"
        ),
        "p": f"font-size:{_px(16)};line-height:2;text-align:justify;margin:0 0 18px;color:#3a3a3a;",
        "lead": (
            f"font-size:{_px(15)};color:#8a8a8a;font-style:italic;"
            f"text-align:center;margin:0 0 14px;"
        ),
        "quote": (
            "margin:20px 0;padding:14px 18px;color:#6b6358;"
            "background:#f5f0e8;border-left:4px solid #c4a77d;"
        ),
        "inset": "background:#faf9f6;border-radius:8px;padding:18px 20px;margin:20px 0;",
        "center": "text-align:center;margin:24px 0;",
        "tagline": "display:none;",
        "img_wrap": "text-align:center;margin:28px 0;",
        "img": "max-width:100%;height:auto;border-radius:4px;",
    },
    "质感": {
        "wrap": (
            f"font-family:'Songti SC',Georgia,serif;color:#3d3428;line-height:2;"
            f"background:#f0ebe3;padding:28px {SIDE_PADDING};max-width:{CONTENT_MAX};margin:0 auto;"
        ),
        "h1": (
            f"font-size:{_px(22)};font-weight:600;color:#2b241c;text-align:left;"
            f"border:1px solid #8b7355;background:#fff;display:inline-block;"
            f"padding:14px 22px;margin:0 0 16px;letter-spacing:0.12em;"
        ),
        "subtitle": (
            f"text-align:left;font-size:{_px(12)};color:#8b7355;"
            f"letter-spacing:0.2em;margin:0 0 28px;"
        ),
        "h2": (
            f"font-size:{_px(14)};font-weight:500;color:#8b7355;"
            f"border-bottom:1px solid #d4c4b0;padding-bottom:8px;margin:36px 0 18px;"
            f"letter-spacing:0.2em;"
        ),
        "p": f"font-size:{_px(16)};line-height:2;text-align:justify;margin:0 0 18px;",
        "lead": (
            f"font-size:{_px(14)};color:#8b7355;border-left:2px solid #d4c4b0;"
            f"padding-left:14px;margin:0 0 14px;"
        ),
        "quote": (
            "margin:22px 0;padding:16px 20px;background:#fff;"
            "border-left:2px solid #8b7355;color:#5a5048;"
        ),
        "inset": (
            "background:#fff;padding:20px;margin:22px 0;"
            "box-shadow:0 4px 16px rgba(0,0,0,0.06);"
        ),
        "center": "text-align:center;margin:24px 0;",
        "tagline": "display:none;",
        "img_wrap": "text-align:center;margin:30px 0;",
        "img": "max-width:100%;box-shadow:0 8px 24px rgba(0,0,0,0.1);",
    },
    "简约": {
        "wrap": (
            f"font-family:-apple-system,'PingFang SC',sans-serif;color:#111;"
            f"line-height:1.85;padding:0 {SIDE_PADDING};max-width:{CONTENT_MAX};margin:0 auto;"
        ),
        "h1": (
            f"font-size:{_px(26)};font-weight:500;text-align:left;color:#000;"
            f"letter-spacing:-0.02em;margin:0 0 8px;line-height:1.35;"
        ),
        "subtitle": (
            f"text-align:left;font-size:{_px(14)};color:#666;"
            f"margin:0 0 28px;padding-bottom:16px;border-bottom:1px solid #e5e5e5;"
        ),
        "h2": (
            f"font-size:{_px(16)};font-weight:600;color:#000;"
            f"border-left:2px solid #000;padding-left:10px;margin:28px 0 14px;"
        ),
        "p": f"font-size:{_px(16)};line-height:1.85;text-align:justify;margin:0 0 16px;",
        "lead": f"font-size:{_px(14)};color:#666;margin:0 0 12px;",
        "quote": (
            "margin:20px 0;padding:8px 0 8px 16px;"
            "border-left:2px solid #ccc;color:#444;"
        ),
        "inset": "background:#f7f7f7;padding:16px;margin:18px 0;",
        "center": "text-align:center;margin:22px 0;font-weight:500;",
        "tagline": "display:none;",
        "img_wrap": "text-align:center;margin:24px 0;",
        "img": "max-width:100%;",
    },
    "清新": {
        "wrap": (
            f"font-family:'PingFang SC',sans-serif;color:#2d4a3e;line-height:2;"
            f"background:#f8fbf9;padding:0 {SIDE_PADDING};max-width:{CONTENT_MAX};margin:0 auto;"
        ),
        "h1": (
            f"font-size:{_px(23)};font-weight:700;text-align:center;color:#1b4332;"
            f"letter-spacing:0.1em;margin:0 0 10px;"
        ),
        "subtitle": (
            f"text-align:center;font-size:{_px(14)};color:#74c69d;"
            f"font-style:italic;margin:0 0 28px;"
        ),
        "h2": (
            f"font-size:{_px(17)};font-weight:700;color:#1a1a1a;"
            f"border-left:5px solid #52b788;padding-left:12px;margin:28px 0 14px;"
        ),
        "p": f"font-size:{_px(16)};line-height:2;text-align:justify;margin:0 0 18px;",
        "lead": f"font-size:{_px(14)};color:#40916c;font-style:italic;text-align:center;",
        "quote": (
            "margin:20px 0;padding:14px 16px;background:#f1faf4;"
            "border-left:4px solid #95d5b2;color:#40916c;border-radius:0 10px 10px 0;"
        ),
        "inset": (
            "background:#eef8f1;border:1px solid #b7dfc9;border-radius:12px;"
            "padding:18px 20px;margin:20px 0;"
        ),
        "center": "text-align:center;margin:24px 0;",
        "tagline": "display:none;",
        "img_wrap": "text-align:center;margin:26px 0;",
        "img": "max-width:100%;border-radius:10px;",
    },
    "可爱": {
        "wrap": (
            f"font-family:'PingFang SC',sans-serif;color:#5c4f56;line-height:1.95;"
            f"background:linear-gradient(165deg,#fff9f0,#fff5f8);"
            f"padding:20px {SIDE_PADDING};max-width:{CONTENT_MAX};margin:0 auto;"
            f"border:2px dashed #ffc8d4;border-radius:16px;"
        ),
        "h1": (
            f"font-size:{_px(24)};font-weight:700;text-align:center;color:#d4567a;"
            f"background:linear-gradient(transparent 58%,#ffe8a3 58%);"
            f"padding:4px 10px;margin:0 0 12px;"
        ),
        "subtitle": (
            f"text-align:center;font-size:{_px(14)};color:#e88aa3;margin:0 0 24px;"
        ),
        "h2": (
            f"font-size:{_px(16)};color:#b84d68;background:#fff0f5;"
            f"border-left:5px solid #ffb7c5;padding:10px 14px;"
            f"border-radius:0 14px 14px 0;margin:24px 0 12px;"
        ),
        "p": f"font-size:{_px(16)};line-height:1.95;text-align:justify;margin:0 0 16px;",
        "lead": f"font-size:{_px(14)};color:#b84d68;font-style:italic;text-align:center;",
        "quote": (
            "margin:18px 0;padding:14px 16px;background:#fff8e7;"
            "border-left:4px solid #ffd666;border-radius:12px;color:#7a5c48;"
        ),
        "inset": (
            "background:#fff;border:2px dashed #ffb7c5;border-radius:14px;"
            "padding:16px;margin:18px 0;"
        ),
        "center": "text-align:center;margin:20px 0;",
        "tagline": "display:none;",
        "img_wrap": "text-align:center;margin:22px 0;",
        "img": "max-width:100%;border-radius:16px;",
    },
}


def get_theme_markup(style: str) -> dict[str, str]:
    return THEME_MARKUP.get(style, THEME_MARKUP["文艺"])
