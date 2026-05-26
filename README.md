# 公众号文章排版编辑器

基于 Streamlit 的微信公众号文章一键排版工具：错别字纠正、轻微润色、文艺风排版、自动配图，预览确认后导出 HTML 粘贴到微信公众平台。

**文本润色默认使用 [DeepSeek](https://api.deepseek.com)（deepseek-v4-pro + 深度思考）。**

## 功能

- **编辑区**：粘贴/修改原始纯文本
- **预览区**：公众号风格 HTML 预览（三毛 / 戴锦华 / 狂阿弥气质导向的轻微润色）
- **一键排版** → **重新排版** / **导出 HTML** / **导出 Markdown**
- HTML：浏览器打开 → 全选复制 → 粘贴微信公众平台图文编辑器

## 快速开始

```bash
cd 公众号自动排版
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # 编辑 .env 填入 DEEPSEEK_API_KEY
streamlit run app.py
```

浏览器打开终端显示的地址（默认 `http://localhost:8501`）。

## 环境变量

| 变量 | 说明 | 默认 |
|------|------|------|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥（必填才启用 AI） | — |
| `DEEPSEEK_BASE_URL` | API 地址 | `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | 文本模型 | `deepseek-v4-pro` |
| `DEEPSEEK_REASONING_EFFORT` | 推理强度 | `high` |
| `DEEPSEEK_THINKING` | 启用深度思考 | `true` |
| `IMAGE_API_KEY` | 配图 API（可选，OpenAI 兼容） | — |
| `IMAGE_BASE_URL` | 配图 API 地址 | `https://api.openai.com/v1` |
| `TEMPERATURE` | 润色随机度 | `0.55` |
| `REQUEST_TIMEOUT` | 请求超时（秒，思考模式建议 300） | `300` |

未配置 `DEEPSEEK_API_KEY` 时进入**演示模式**：仅做基础分段与占位配图，不会调用大模型。

DeepSeek 不提供文生图；若不配置 `IMAGE_API_KEY`，配图将使用占位图，可在公众号后台替换为实际上传图片。

## DeepSeek 调用说明

项目使用官方 OpenAI SDK 对接 DeepSeek，等效于：

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
)

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[...],
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}},
)
```

## 粘贴到微信公众平台

1. 排版满意后点击 **导出 HTML**，用浏览器打开下载的文件
2. `Cmd+A` 全选 → `Cmd+C` 复制
3. 登录 [微信公众平台](https://mp.weixin.qq.com) → 素材管理 → 新建图文 → 正文区粘贴
4. 配图若未显示，可在预览区下方下载 **配图 ZIP** 后上传替换

## 项目结构

```
app.py           # Streamlit 主界面
processor.py     # 排版流水线
prompts.py       # 润色提示词
llm_client.py    # DeepSeek 调用
image_gen.py     # 配图生成
formatter.py     # Markdown / 预览 HTML
config.py        # 配置
```

## 注意事项

- 润色遵循「忠于原文、轻微修改」原则，不会大段改写
- 重新排版会保持原意但调整段落节奏与 emphasis
- 开启深度思考时响应较慢，属正常现象
- 请遵守 DeepSeek 服务条款与内容政策
