"""
风格主题
--------
五种公众号排版：预览 CSS + 风格提示词 + 导出用 class 名。
"""

from __future__ import annotations

STYLE_PRESETS = ["文艺", "质感", "简约", "清新", "可爱"]

# 预览 HTML 根节点 class：wechat-article preset-xxx
PRESET_CLASS: dict[str, str] = {
    "文艺": "preset-wenyi",
    "质感": "preset-zhigan",
    "简约": "preset-jianyue",
    "清新": "preset-qingxin",
    "可爱": "preset-keai",
}

# 各风格完整预览样式（覆盖 formatter 中的通用规则）
THEME_CSS: dict[str, str] = {
    "文艺": """
/* 参照：墨绿标题 + 米色引用 + 左绿条小节标题 */
.wechat-article.preset-wenyi {
    font-family: "Noto Serif SC", "Songti SC", Georgia, serif;
    color: #3a3a3a;
    background: #fff;
}
.wechat-article.preset-wenyi .article-main-title {
    font-size: 1.45em;
    font-weight: 600;
    color: #1b4332;
    text-align: center;
    border: none;
    display: block;
    padding: 0;
    letter-spacing: 0.2em;
    margin-bottom: 0.35em;
}
.wechat-article.preset-wenyi .article-subtitle {
    color: #9ca3af;
    font-style: italic;
    font-size: 0.9em;
    letter-spacing: 0.04em;
}
.wechat-article.preset-wenyi h2 {
    font-size: 1.05em;
    font-weight: 600;
    color: #1a1a1a;
    text-align: left;
    border-left: 4px solid #52b788;
    padding: 4px 0 4px 14px;
    margin: 2.2em 0 1em;
    letter-spacing: 0.06em;
}
.wechat-article.preset-wenyi blockquote,
.wechat-article.preset-wenyi .pull-quote {
    background: #f5f0e8;
    border: none;
    border-left: 4px solid #c4a77d;
    color: #6b6358;
    text-align: left;
    font-style: normal;
    padding: 14px 18px;
    border-radius: 0 6px 6px 0;
}
.wechat-article.preset-wenyi .para-lead {
    color: #8a8a8a;
    text-align: center;
    font-style: italic;
}
.wechat-article.preset-wenyi .para-inset {
    background: #faf9f6;
    border: none;
    border-radius: 8px;
    padding: 16px 18px;
}
.wechat-article.preset-wenyi .para-center p {
    color: #555;
    letter-spacing: 0.08em;
}
.wechat-article.preset-wenyi strong.emph-strong {
    color: #1b4332 !important;
}
.wechat-article.preset-wenyi .text-edit {
    background: linear-gradient(180deg, transparent 55%, #fff59d 55%);
    border-bottom: none;
    box-decoration-break: clone;
}
.wechat-article.preset-wenyi .paren-note { color: #a8a29e; }
""",
    "质感": """
/* 参照：梵几米色底 + 白卡片 + 棕褐编辑感 */
.wechat-article.preset-zhigan {
    font-family: "Noto Serif SC", "Songti SC", Georgia, serif;
    color: #3d3428;
    background: #f0ebe3;
    border-radius: 8px;
    padding: 32px 24px 40px;
    box-shadow: inset 0 0 0 1px rgba(139, 115, 85, 0.12);
}
.wechat-article.preset-zhigan .article-main-title {
    font-size: 1.35em;
    color: #2b241c;
    text-align: left;
    display: inline-block;
    border: 1px solid #8b7355;
    background: #fff;
    padding: 14px 22px;
    letter-spacing: 0.12em;
    margin: 0 0 0.5em;
}
.wechat-article.preset-zhigan .article-subtitle {
    text-align: left;
    color: #8b7355;
    font-style: normal;
    font-size: 0.82em;
    letter-spacing: 0.2em;
    text-transform: uppercase;
}
.wechat-article.preset-zhigan h2 {
    font-size: 0.95em;
    font-weight: 500;
    color: #8b7355;
    border-left: none;
    border-bottom: 1px solid #d4c4b0;
    padding: 0 0 8px 0;
    margin: 2.5em 0 1.2em;
    letter-spacing: 0.25em;
    text-transform: uppercase;
}
.wechat-article.preset-zhigan blockquote,
.wechat-article.preset-zhigan .pull-quote {
    background: #fff;
    border-left: 2px solid #8b7355;
    color: #5a5048;
    padding: 16px 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.wechat-article.preset-zhigan .para-inset {
    background: #fff;
    border: none;
    box-shadow: 0 4px 20px rgba(61, 52, 40, 0.08);
    border-radius: 4px;
}
.wechat-article.preset-zhigan .para-lead {
    color: #8b7355;
    text-align: left;
    border-left: 2px solid #d4c4b0;
    padding-left: 14px;
}
.wechat-article.preset-zhigan strong.emph-strong {
    color: #6b5344 !important;
}
.wechat-article.preset-zhigan .text-edit {
    background: transparent;
    border-bottom: 2px solid #c9a86c;
}
.wechat-article.preset-zhigan .art-figure img {
    border-radius: 2px;
    box-shadow: 0 8px 28px rgba(0,0,0,0.1);
}
""",
    "简约": """
/* 极简黑白：左对齐大标题 + 细线小节 */
.wechat-article.preset-jianyue {
    font-family: -apple-system, "PingFang SC", "Helvetica Neue", sans-serif;
    color: #111;
    background: #fff;
}
.wechat-article.preset-jianyue .article-main-title {
    font-size: 1.5em;
    font-weight: 500;
    text-align: left;
    color: #000;
    border: none;
    display: block;
    padding: 0;
    letter-spacing: -0.02em;
    margin-bottom: 0.25em;
    line-height: 1.35;
}
.wechat-article.preset-jianyue .article-subtitle {
    text-align: left;
    color: #666;
    font-style: normal;
    font-size: 0.85em;
    margin-bottom: 2em;
    padding-bottom: 1em;
    border-bottom: 1px solid #e5e5e5;
}
.wechat-article.preset-jianyue h2 {
    font-size: 1em;
    font-weight: 600;
    color: #000;
    border-left: 2px solid #000;
    padding-left: 10px;
    margin: 2em 0 0.8em;
    letter-spacing: 0;
}
.wechat-article.preset-jianyue blockquote,
.wechat-article.preset-jianyue .pull-quote {
    background: transparent;
    border-left: 2px solid #ccc;
    color: #444;
    padding: 8px 0 8px 16px;
    font-style: normal;
}
.wechat-article.preset-jianyue .para-inset {
    background: #f7f7f7;
    border: none;
    border-radius: 0;
    padding: 16px;
}
.wechat-article.preset-jianyue .para-center p {
    font-weight: 500;
    color: #222;
}
.wechat-article.preset-jianyue .text-edit {
    background: #efefef;
    border-bottom: none;
}
.wechat-article.preset-jianyue .paren-note { color: #888; font-style: normal; }
""",
    "清新": """
/* 参照：鼠尾草绿 + 黄底高亮 + 圆角绿卡片 */
.wechat-article.preset-qingxin {
    font-family: "PingFang SC", sans-serif;
    color: #2d4a3e;
    background: linear-gradient(180deg, #f8fbf9 0%, #fff 120px);
}
.wechat-article.preset-qingxin .article-main-title {
    font-size: 1.42em;
    font-weight: 700;
    color: #1b4332;
    text-align: center;
    border: none;
    display: block;
    letter-spacing: 0.1em;
}
.wechat-article.preset-qingxin .article-subtitle {
    color: #74c69d;
    font-style: italic;
}
.wechat-article.preset-qingxin h2 {
    font-size: 1.08em;
    font-weight: 700;
    color: #1a1a1a;
    border-left: 5px solid #52b788;
    padding-left: 12px;
    text-align: left;
    margin: 2em 0 0.9em;
}
.wechat-article.preset-qingxin blockquote,
.wechat-article.preset-qingxin .pull-quote {
    background: #f1faf4;
    border-left: 4px solid #95d5b2;
    color: #40916c;
    border-radius: 0 10px 10px 0;
}
.wechat-article.preset-qingxin .para-inset {
    background: #eef8f1;
    border: 1px solid #b7dfc9;
    border-radius: 12px;
    padding: 18px 20px;
}
.wechat-article.preset-qingxin .para-center p {
    background: rgba(255, 235, 59, 0.35);
    display: inline-block;
    padding: 6px 12px;
    border-radius: 4px;
    color: #1b4332;
}
.wechat-article.preset-qingxin strong.emph-strong {
    color: #1b4332 !important;
}
.wechat-article.preset-qingxin .text-edit {
    background: rgba(255, 235, 59, 0.5);
    border-bottom: none;
    padding: 0 2px;
    border-radius: 2px;
}
.wechat-article.preset-qingxin .paren-note { color: #74a88a; }
""",
    "可爱": """
/* 手账风：粉彩 + 荧光笔划重点 + 虚线框 */
.wechat-article.preset-keai {
    font-family: "PingFang SC", sans-serif;
    color: #5c4f56;
    background: linear-gradient(165deg, #fff9f0 0%, #fff5f8 100%);
    border: 2px dashed #ffc8d4;
    border-radius: 16px;
    padding: 24px 20px 32px;
}
.wechat-article.preset-keai .article-main-title {
    font-size: 1.5em;
    font-weight: 700;
    color: #d4567a;
    text-align: center;
    border: none;
    background: linear-gradient(180deg, transparent 58%, #ffe8a3 58%);
    display: inline-block;
    padding: 2px 8px;
}
.wechat-article.preset-keai .article-subtitle {
    color: #e88aa3;
    font-style: normal;
}
.wechat-article.preset-keai h2 {
    font-size: 1em;
    color: #b84d68;
    background: #fff0f5;
    border-left: 5px solid #ffb7c5;
    border-radius: 0 14px 14px 0;
    padding: 10px 14px;
    margin: 1.8em 0 0.8em;
}
.wechat-article.preset-keai blockquote,
.wechat-article.preset-keai .pull-quote {
    background: #fff8e7;
    border-left: 4px solid #ffd666;
    border-radius: 12px;
    color: #7a5c48;
}
.wechat-article.preset-keai .para-inset {
    background: #fff;
    border: 2px dashed #ffb7c5;
    border-radius: 14px;
}
.wechat-article.preset-keai strong.emph-strong {
    color: #d4567a !important;
    background: linear-gradient(180deg, transparent 65%, #ffd6e8 65%);
}
.wechat-article.preset-keai .text-edit {
    background: linear-gradient(180deg, transparent 60%, #ffd6e8 60%);
    border-bottom: none;
}
.wechat-article.preset-keai .art-figure img { border-radius: 16px; }
""",
}


def build_style_prompt(style_preset: str, style_custom: str) -> str:
    refs = {
        "文艺": (
            "版式参照观夏/文学公众号：墨绿主标题居中、英文副标题灰斜体、"
            "小节标题仅偶尔使用（左绿竖线+黑字），米色底引用块；"
            "多用 pull_quote、lead、center，少用 section_heading。"
        ),
        "质感": (
            "版式参照梵几：整页米色底、标题白底描边框左对齐、"
            "小节标题为细线分隔+大写感（全文最多 1 个小节标题）、"
            "段落多用 inset 白卡片；少用 tagline。"
        ),
        "简约": (
            "极简杂志风：左对齐大标题、细黑线小节、无背景引用、"
            "几乎不用 section_heading/tagline，靠 **加粗** 与段落节奏。"
        ),
        "清新": (
            "版式参照你提供的清新样张：鼠尾草绿标题、粗绿条小节标题、"
            "圆角浅绿 inset 卡片、居中句可单独成段；"
            "section_heading 全文最多 2 个。"
        ),
        "可爱": (
            "手账拼贴：粉标题荧光笔划重点、虚线圆角卡片 inset、"
            "活泼 **加粗**；小节标题最多 1～2 个。"
        ),
    }
    parts = [
        refs.get(style_preset, ""),
        f"整体气质：【{style_preset}】。",
        "润色融合三毛的真挚、戴锦华的思辨、狂阿弥的亲切留白。",
        "【重要】section_heading 全文最多 2 个（长文最多 3 个），多数段落必须为 null；"
        "tagline 全部 null；pull_quote 全文最多 2 个；subtitle 仅文章顶部一句或 null。",
    ]
    if style_custom.strip():
        parts.append(f"用户补充：{style_custom.strip()}")
    return "\n".join(p for p in parts if p)
