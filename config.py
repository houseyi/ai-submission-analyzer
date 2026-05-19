import os
from dataclasses import dataclass, field
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass
class ModelConfig:
    provider: str = "deepseek"
    api_key: str = ""
    base_url: str = ""
    model_name: str = ""

    PROVIDERS = {
        "deepseek": {
            "base_url": "https://api.deepseek.com",
            "model_name": "deepseek-chat",
        },
        "qwen": {
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "model_name": "qwen-turbo",
        },
        "glm": {
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "model_name": "glm-4-flash",
        },
        "kimi": {
            "base_url": "https://api.moonshot.cn/v1",
            "model_name": "moonshot-v1-8k",
        },
    }

    def __post_init__(self):
        if self.provider in self.PROVIDERS:
            cfg = self.PROVIDERS[self.provider]
            if not self.base_url:
                self.base_url = cfg["base_url"]
            if not self.model_name:
                self.model_name = cfg["model_name"]
        if not self.api_key:
            env_key = f"{self.provider.upper()}_API_KEY"
            self.api_key = os.getenv(env_key, os.getenv("AI_API_KEY", ""))


@dataclass
class AppConfig:
    model: ModelConfig = field(default_factory=ModelConfig)
    max_input_length: int = 5000
    temperature: float = 0.3
    categories: list = field(default_factory=lambda: [
        "教育", "劳动", "校园", "其他"
    ])


def create_config(
    provider: str = "deepseek",
    api_key: Optional[str] = None,
    model_name: Optional[str] = None,
) -> AppConfig:
    model = ModelConfig(provider=provider)
    if api_key:
        model.api_key = api_key
    if model_name:
        model.model_name = model_name
    return AppConfig(model=model)
