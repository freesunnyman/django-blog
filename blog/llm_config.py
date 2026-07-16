"""
多模型问答服务配置文件
支持配置多种国内主流大模型 API
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# 模型配置 - 在 .env 文件中设置对应的 API Key 即可启用
# 所有模型统一使用 OpenAI 兼容接口格式
# ============================================================

MODEL_CONFIGS = {
    # 通义千问 (阿里云)
    "qwen": {
        "name": "通义千问",
        "provider": "openai_compatible",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "api_key_env": "QWEN_API_KEY",
        "models": ["qwen-turbo", "qwen-plus", "qwen-max", "qwen-long"],
        "default_model": "qwen-plus",
        "vision_models": ["qwen-vl-plus", "qwen-vl-max"],
    },
    # 豆包 (字节跳动 / 火山引擎)
    "doubao": {
        "name": "豆包",
        "provider": "openai_compatible",
        "base_url": "https://ark.cn-beijing.volces.com/api/coding/v3",
        "api_key_env": "DOUBAO_API_KEY",
        "models": ["doubao-seed-2.0-code", "doubao-seed-2.0-pro", "doubao-seed-2.0-lite"],
        "default_model": "doubao-seed-2.0-lite",
        "vision_models": ["doubao-seed-2.0-pro"],
    },
    # DeepSeek
    "deepseek": {
        "name": "DeepSeek",
        "provider": "openai_compatible",
        "base_url": "https://api.deepseek.com/v1",
        "api_key_env": "DEEPSEEK_API_KEY",
        "models": ["deepseek-chat", "deepseek-coder", "deepseek-reasoner"],
        "default_model": "deepseek-chat",
        "vision_models": [],
    },
    # 智谱 AI (GLM)
    "zhipu": {
        "name": "智谱清言",
        "provider": "openai_compatible",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "api_key_env": "ZHIPU_API_KEY",
        "models": ["glm-4-flash", "glm-4", "glm-4-plus"],
        "default_model": "glm-4-flash",
        "vision_models": ["glm-4v", "glm-4v-flash"],
    },
    # Kimi (月之暗面)
    "kimi": {
        "name": "Kimi",
        "provider": "openai_compatible",
        "base_url": "https://api.moonshot.cn/v1",
        "api_key_env": "KIMI_API_KEY",
        "models": ["moonshot-v1-8k", "moonshot-v1-32k", "moonshot-v1-128k"],
        "default_model": "moonshot-v1-8k",
        "vision_models": [],
    },
    # 零一万物 (01.AI / Yi)
    "lingyiwanwu": {
        "name": "零一万物",
        "provider": "openai_compatible",
        "base_url": "https://api.lingyiwanwu.com/v1",
        "api_key_env": "LINGYIWANWU_API_KEY",
        "models": ["yi-large", "yi-large-turbo", "yi-medium", "yi-spark"],
        "default_model": "yi-medium",
        "vision_models": ["yi-large-vision"],
    },
    # 百川智能
    "baichuan": {
        "name": "百川智能",
        "provider": "openai_compatible",
        "base_url": "https://api.baichuan-ai.com/v1",
        "api_key_env": "BAICHUAN_API_KEY",
        "models": ["Baichuan4", "Baichuan3-Turbo", "Baichuan3-Turbo-128k"],
        "default_model": "Baichuan3-Turbo",
        "vision_models": [],
    },
    # 讯飞星火
    "spark": {
        "name": "讯飞星火",
        "provider": "openai_compatible",
        "base_url": "https://spark-api-open.xf-yun.com/v1",
        "api_key_env": "SPARK_API_KEY",
        "models": ["generalv3.5", "generalv3", "4.0Ultra"],
        "default_model": "generalv3.5",
        "vision_models": [],
    },
}

# ============================================================
# 服务配置
# ============================================================

# 系统提示词
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "你是一个智能助手，请用中文准确、简洁地回答用户的问题。",
)
