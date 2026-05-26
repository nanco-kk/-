"""
配置模块
--------
从项目根目录的 .env 文件读取 DeepSeek / 配图 API 等环境变量。
启动时强制以 .env 覆盖系统环境变量，避免 shell 里残留的占位密钥生效。
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# 项目根目录 .env 的绝对路径（不依赖运行时工作目录）
_ENV_PATH = Path(__file__).resolve().parent / ".env"
# override=True：.env 中的值优先于系统环境变量
load_dotenv(_ENV_PATH, override=True)

# 常见占位符片段，用于识别未正确配置的密钥
_PLACEHOLDER_FRAGMENTS = (
    "your-key",
    "your-deepseek-key",
    "sk-your",
    "xxx",
    "placeholder",
    "填在这里",
)


def _env_bool(name: str, default: bool = False) -> bool:
    """读取布尔型环境变量。"""
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _is_valid_api_key(key: str) -> bool:
    """判断 API Key 是否为有效值（非空且非占位符）。"""
    key = key.strip()
    if not key or len(key) < 10:
        return False
    lower = key.lower()
    return not any(frag in lower for frag in _PLACEHOLDER_FRAGMENTS)


@dataclass(frozen=True)
class Settings:
    """应用全局配置项。"""

    # ── DeepSeek 文本润色 ──
    deepseek_api_key: str
    deepseek_base_url: str
    deepseek_model: str
    reasoning_effort: str
    deepseek_thinking: bool

    # ── 配图（可选，OpenAI 兼容接口）──
    image_api_key: str
    image_base_url: str
    image_model: str

    # ── 通用参数 ──
    max_tokens: int
    temperature: float
    request_timeout: float

    @classmethod
    def from_env(cls) -> "Settings":
        """从当前环境变量构建配置对象。"""
        deepseek_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        openai_key = os.getenv("OPENAI_API_KEY", "").strip()

        return cls(
            deepseek_api_key=deepseek_key,
            deepseek_base_url=os.getenv(
                "DEEPSEEK_BASE_URL", "https://api.deepseek.com"
            ).rstrip("/"),
            deepseek_model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro"),
            reasoning_effort=os.getenv("DEEPSEEK_REASONING_EFFORT", "high"),
            deepseek_thinking=_env_bool("DEEPSEEK_THINKING", default=True),
            image_api_key=os.getenv("IMAGE_API_KEY", openai_key),
            image_base_url=os.getenv(
                "IMAGE_BASE_URL", "https://api.openai.com/v1"
            ).rstrip("/"),
            image_model=os.getenv("IMAGE_MODEL", "dall-e-3"),
            max_tokens=int(os.getenv("MAX_TOKENS", "8192")),
            temperature=float(os.getenv("TEMPERATURE", "0.62")),
            request_timeout=float(os.getenv("REQUEST_TIMEOUT", "300")),
        )

    @property
    def llm_configured(self) -> bool:
        """DeepSeek 密钥是否已正确配置。"""
        return _is_valid_api_key(self.deepseek_api_key)

    @property
    def image_configured(self) -> bool:
        """配图 API 是否可用。"""
        return _is_valid_api_key(self.image_api_key)

    @property
    def env_file_loaded(self) -> bool:
        """.env 文件是否存在。"""
        return _ENV_PATH.exists()


def reload_settings() -> Settings:
    """重新加载 .env 并返回最新配置（Streamlit 热重载时可用）。"""
    load_dotenv(_ENV_PATH, override=True)
    return Settings.from_env()


# 模块级默认配置实例
settings = Settings.from_env()
