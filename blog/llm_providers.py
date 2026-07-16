"""
模型 Provider 注册与管理
"""
import os
from openai import OpenAI
from .llm_config import MODEL_CONFIGS


def get_available_providers():
    """获取所有已配置 API Key 的可用模型提供商"""
    providers = {}
    for key, cfg in MODEL_CONFIGS.items():
        api_key = os.getenv(cfg["api_key_env"], "")
        if api_key:
            providers[key] = {
                "name": cfg["name"],
                "models": cfg["models"],
                "default_model": cfg["default_model"],
                "vision_models": cfg.get("vision_models", []),
                "support_vision": len(cfg.get("vision_models", [])) > 0,
            }
    return providers


def get_client(provider_key: str) -> OpenAI:
    """获取指定提供商的 OpenAI 兼容客户端"""
    cfg = MODEL_CONFIGS.get(provider_key)
    if not cfg:
        raise ValueError(f"未知的模型提供商: {provider_key}")

    api_key = os.getenv(cfg["api_key_env"], "")
    if not api_key:
        raise ValueError(f"未配置 {cfg['name']} 的 API Key，请在 .env 中设置 {cfg['api_key_env']}")

    return OpenAI(api_key=api_key, base_url=cfg["base_url"])


def get_model_config(provider_key: str) -> dict:
    """获取指定提供商的配置"""
    cfg = MODEL_CONFIGS.get(provider_key)
    if not cfg:
        raise ValueError(f"未知的模型提供商: {provider_key}")
    return cfg
