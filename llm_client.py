"""
DeepSeek 大模型客户端
--------------------
通过 OpenAI 官方 SDK 调用 DeepSeek Chat Completions API。
支持深度思考（thinking）与 reasoning_effort 参数。
"""

from __future__ import annotations

from typing import Generator, Optional

from openai import APIStatusError, OpenAI

from config import settings


class LLMError(Exception):
    """大模型调用相关错误。"""


def _get_client() -> OpenAI:
    """创建 DeepSeek API 客户端。"""
    if not settings.llm_configured:
        raise LLMError(
            "未配置有效的 DEEPSEEK_API_KEY。\n"
            "请在项目根目录 .env 文件中填入真实密钥，保存后重启应用。"
        )
    return OpenAI(
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
        timeout=settings.request_timeout,
    )


def _build_extra_body() -> dict:
    """构建深度思考等扩展参数。"""
    if not settings.deepseek_thinking:
        return {}
    return {"thinking": {"type": "enabled"}}


def _friendly_api_error(exc: Exception) -> str:
    """将 API 异常转为用户可读的中文提示。"""
    if isinstance(exc, APIStatusError):
        if exc.status_code == 401:
            return (
                "DeepSeek 认证失败（401）：API Key 无效或已过期。\n"
                "请检查 .env 中 DEEPSEEK_API_KEY 是否为平台复制的完整密钥，"
                "修改后保存并重启 Streamlit。"
            )
        if exc.status_code == 404:
            return (
                f"DeepSeek 模型不存在（404）：{settings.deepseek_model}。\n"
                "请确认 DEEPSEEK_MODEL 名称是否正确。"
            )
    return f"DeepSeek API 请求失败: {exc}"


def chat_completion(
    system: str,
    user: str,
    *,
    temperature: Optional[float] = None,
) -> str:
    """
    发送对话请求并返回模型正文。
    system: 系统提示词（角色与规则）
    user:   用户输入（待排版文章）
    """
    client = _get_client()
    kwargs = {
        "model": settings.deepseek_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "temperature": temperature if temperature is not None else settings.temperature,
        "max_tokens": settings.max_tokens,
        "reasoning_effort": settings.reasoning_effort,
    }
    extra_body = _build_extra_body()
    if extra_body:
        kwargs["extra_body"] = extra_body

    try:
        response = client.chat.completions.create(**kwargs)
    except Exception as e:
        raise LLMError(_friendly_api_error(e)) from e

    try:
        message = response.choices[0].message
        content = (message.content or "").strip()
        if content:
            return content
        # 部分思考模型可能把正文放在 reasoning_content
        reasoning = getattr(message, "reasoning_content", None)
        if reasoning and str(reasoning).strip():
            return str(reasoning).strip()
    except (AttributeError, IndexError, TypeError) as e:
        raise LLMError(f"模型返回格式异常: {response}") from e

    raise LLMError("模型未返回有效正文内容，请稍后重试。")


def stream_chat_completion(
    system: str,
    user: str,
) -> Generator[str, None, None]:
    """流式输出（预留接口，当前界面未使用）。"""
    client = _get_client()
    kwargs = {
        "model": settings.deepseek_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": True,
        "temperature": settings.temperature,
        "max_tokens": settings.max_tokens,
        "reasoning_effort": settings.reasoning_effort,
    }
    extra_body = _build_extra_body()
    if extra_body:
        kwargs["extra_body"] = extra_body

    try:
        stream = client.chat.completions.create(**kwargs)
        for chunk in stream:
            delta = chunk.choices[0].delta
            text = getattr(delta, "content", None)
            if text:
                yield text
    except Exception as e:
        raise LLMError(_friendly_api_error(e)) from e
