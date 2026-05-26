"""
Streamlit 主界面
----------------
简洁流程：粘贴原文 → 一键排版 → 预览 → 导出。
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st

import config as config_module
from formatter import get_preview_css
from llm_client import LLMError
from image_bundle import build_images_zip
from processor import ProcessResult, local_demo_process, process_article
from style_themes import STYLE_PRESETS

config_module.settings = config_module.reload_settings()

st.set_page_config(
    page_title="公众号文章排版编辑器",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_DEFAULTS = {
    "draft": "",
    "result": None,
    "status": "idle",
    "error": "",
    "retry_count": 0,
    "image_cache": {},
    "style_preset": "文艺",
    "style_custom": "",
}


def _init_state() -> None:
    for key, val in _DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _run_format(is_retry: bool = False) -> None:
    text = st.session_state.draft.strip()
    if not text:
        st.session_state.error = "请先输入或粘贴文章内容"
        return

    st.session_state.error = ""
    try:
        with st.spinner("正在润色排版并生成配图，请稍候…"):
            kwargs = {
                "is_retry": is_retry,
                "image_url_cache": st.session_state.image_cache,
                "style_preset": st.session_state.style_preset,
                "style_custom": st.session_state.style_custom,
            }
            if config_module.settings.llm_configured:
                result = process_article(text, **kwargs)
                st.session_state.image_cache = result.image_url_cache
            else:
                result = local_demo_process(text, **kwargs)
                st.session_state.error = (
                    "提示：未检测到有效的 DEEPSEEK_API_KEY，已使用本地演示模式。"
                )
        st.session_state.result = result
        st.session_state.status = "ready"
        if is_retry:
            st.session_state.retry_count += 1
    except (LLMError, ValueError) as e:
        st.session_state.error = str(e)
        st.session_state.status = "idle"


def _export_filename(title: str) -> str:
    safe = "".join(c if c.isalnum() or c in "._-" else "_" for c in title)[:40]
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    return f"{safe or 'article'}_{ts}.md"


# ══════════════════════════════════════════════════════════════
# 全局样式
# ══════════════════════════════════════════════════════════════
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; max-width: 920px; }
    .hero {
        background: linear-gradient(160deg, #faf8f5 0%, #f5efe6 100%);
        border-radius: 18px;
        padding: 32px 28px 26px;
        margin-bottom: 24px;
        border: 1px solid #e5ddd2;
        text-align: center;
    }
    .hero-title-wrap {
        display: inline-block;
        border: 1px solid #2c2418;
        padding: 14px 28px;
        margin-bottom: 16px;
        background: #fff;
    }
    .hero-title-wrap h1 {
        font-family: "Noto Serif SC", "Songti SC", Georgia, serif !important;
        font-size: 1.55rem !important;
        font-weight: 600 !important;
        color: #2c2418 !important;
        margin: 0 !important;
        padding: 0 !important;
        letter-spacing: 0.14em !important;
        border: none !important;
    }
    .hero-desc {
        color: #6b5f52;
        font-size: 0.95rem;
        line-height: 1.75;
        margin: 0;
    }
    .section-card {
        background: #ffffff;
        border: 1px solid #ebe4da;
        border-radius: 14px;
        padding: 20px 22px;
        margin-bottom: 18px;
        box-shadow: 0 2px 12px rgba(44, 36, 24, 0.04);
    }
    .section-label {
        font-size: 0.92rem;
        font-weight: 600;
        color: #5c4f42;
        margin-bottom: 12px;
        letter-spacing: 0.04em;
    }
    .preview-shell {
        background: #fffdf9;
        border: 1px solid #ebe4da;
        border-radius: 14px;
        padding: 24px 32px;
        min-height: 300px;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.8);
    }
    .preview-empty {
        color: #b5a99a;
        text-align: center;
        padding: 90px 20px;
        font-size: 0.95rem;
    }
    .status-ok {
        color: #3d7a4a;
        font-size: 0.88rem;
        padding: 8px 12px;
        background: #edf7ef;
        border-radius: 8px;
        margin: 8px 0;
    }
    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(135deg, #c9a86c, #b8925a) !important;
        border: none !important;
        color: white !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
    }
    div[data-testid="stDownloadButton"] button {
        background: #5c4f42 !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
    }
    .stTextArea textarea, .stTextInput input {
        border-radius: 10px !important;
        border-color: #e0d6c8 !important;
    }
    hr { margin: 1.2rem 0; border-color: #ebe4da; }
    </style>
    """,
    unsafe_allow_html=True,
)

_init_state()

# ── 页头 ──
st.markdown(
    """
    <div class="hero">
        <div class="hero-title-wrap">
            <h1>📝 公众号文章排版编辑器</h1>
        </div>
        <p class="hero-desc">
            粘贴原文，一键润色排版。括号旁注为灰斜体小字，加粗正常显示；
            <span style="border-bottom:2px solid #e6b422;background:#fff8e0">黄底</span>
            为 AI 修改。文风融合三毛、戴锦华、狂阿弥，版式支持卡片/居中/导语等。
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── 风格 ──
with st.container():
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<p class="section-label">🎨 整体风格</p>', unsafe_allow_html=True)
    c1, c2 = st.columns([1, 2])
    with c1:
        st.selectbox("色调", STYLE_PRESETS, key="style_preset", label_visibility="collapsed")
    with c2:
        st.text_input(
            "风格补充",
            key="style_custom",
            placeholder="可选：如偏清新、句子短一些、标题活泼…",
            label_visibility="collapsed",
        )
    st.markdown("</div>", unsafe_allow_html=True)

# ── 编辑区 ──
st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">✏️ 编辑区</p>', unsafe_allow_html=True)
st.text_area(
    "原文",
    height=260,
    placeholder="在此粘贴文章，段落之间空一行。\n可用全角括号（旁注）或半角括号(note)。AI 会用 **加粗** 标出重点。",
    label_visibility="collapsed",
    key="draft",
)
st.markdown("</div>", unsafe_allow_html=True)

# ── 按钮 ──
st.markdown("#### 导出与操作")
b1, b2, b3, b4 = st.columns(4)

with b1:
    if st.button("✨ 一键排版", type="primary", use_container_width=True):
        _run_format(is_retry=False)
        st.rerun()
with b2:
    if st.session_state.status == "ready":
        if st.button("🔄 重新排版", use_container_width=True):
            _run_format(is_retry=True)
            st.rerun()
with b3:
    if st.session_state.status == "ready" and st.session_state.result:
        r: ProcessResult = st.session_state.result
        st.download_button(
            "📋 导出 HTML",
            data=r.export_html,
            file_name=_export_filename(r.title).replace(".md", ".html"),
            mime="text/html",
            use_container_width=True,
        )
with b4:
    if st.session_state.status == "ready" and st.session_state.result:
        r = st.session_state.result
        st.download_button(
            "📄 导出 Markdown",
            data=r.markdown,
            file_name=_export_filename(r.title),
            mime="text/markdown",
            use_container_width=True,
        )

if st.session_state.error:
    st.warning(st.session_state.error)

if st.session_state.status == "ready" and st.session_state.result:
    n = st.session_state.retry_count
    extra = f"（第 {n + 1} 次排版）" if n else ""
    st.markdown(
        f'<p class="status-ok">排版完成{extra}。下载 <b>HTML</b> 后浏览器打开，全选复制粘贴到微信公众平台即可。</p>',
        unsafe_allow_html=True,
    )
    with st.expander("📖 粘贴到微信公众平台"):
        st.markdown(
            """
            1. 点击 **导出 HTML**，用浏览器打开下载的文件  
            2. `Cmd+A` 全选 → `Cmd+C` 复制  
            3. 打开 [微信公众平台](https://mp.weixin.qq.com) → 素材管理 → 新建图文 → 正文区粘贴  
            4. 样式与预览区一致；配图若未显示，可用下方 **配图 ZIP** 上传替换  
            """
        )

# ── 预览区 ──
st.markdown('<p class="section-label" style="margin-top:8px">👁️ 预览区</p>', unsafe_allow_html=True)

if st.session_state.result:
    result = st.session_state.result
    preset = result.style_preset
    st.markdown(
        '<p class="preview-legend">'
        '图例：<span class="mark">黄底</span> = AI 修改 · '
        '<span style="font-size:0.82em;color:#999;font-style:italic">（括号）</span> = 旁注 · '
        '<strong style="font-weight:700">加粗</strong> = 重点'
        '</p>',
        unsafe_allow_html=True,
    )
    st.markdown(get_preview_css(preset), unsafe_allow_html=True)
    st.markdown(
        f'<div class="preview-shell">{result.preview_html}</div>',
        unsafe_allow_html=True,
    )
    with st.expander("📄 Markdown 源码（备用）"):
        st.code(result.markdown, language="markdown")
    with st.expander("🔍 HTML 源码（可复制）"):
        st.code(result.export_html, language="html")
    if result.image_records:
        st.caption("配图预览")
        cols = st.columns(min(len(result.image_records), 3))
        for i, rec in enumerate(result.image_records):
            with cols[i % len(cols)]:
                st.image(rec["url"], caption=rec["prompt"][:36])
        urls_sig = "|".join(rec["url"] for rec in result.image_records)
        zip_key = f"img_zip_{urls_sig}"
        if zip_key not in st.session_state:
            with st.spinner("正在打包配图…"):
                st.session_state[zip_key] = build_images_zip(result.image_records)
        st.download_button(
            "📥 一键下载全部配图（ZIP）",
            data=st.session_state[zip_key],
            file_name=f"{_export_filename(result.title).replace('.md', '')}_images.zip",
            mime="application/zip",
            use_container_width=False,
        )
else:
    st.markdown(
        '<div class="preview-shell"><p class="preview-empty">'
        "排版完成后，公众号风格预览将显示在这里"
        "</p></div>",
        unsafe_allow_html=True,
    )

# ── 侧边栏 ──
with st.sidebar:
    st.markdown("### 使用说明")
    st.markdown(
        """
        1. 选择风格（文艺≈观夏 / 质感≈梵几 / 可爱≈手账风）  
        2. 粘贴原文，括号内容会保留并小号灰斜体显示  
        3. **一键排版** → 预览区查看成稿  
        4. 黄底 = AI 轻微修改处 · 加粗 = 重点  
        5. **导出 HTML** → 浏览器打开 → 全选复制 → 粘贴微信公众平台  
        6. 配图可 **一键下载 ZIP** 后在后台上传  
        """
    )
    st.divider()
    if config_module.settings.env_file_loaded:
        st.success("已加载 .env")
    if config_module.settings.llm_configured:
        st.success(f"DeepSeek · {config_module.settings.deepseek_model}")
    else:
        st.error("请配置 DEEPSEEK_API_KEY")
