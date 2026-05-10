import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()


def get_chat_model(model_name=None):
    api_key = os.getenv("DASHSCOPE_API_KEY")
    base_url = os.getenv("DASHSCOPE_API_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    
    if not model_name:
        model_name = os.getenv("DEFAULT_MODEL", "qwen3.5-plus")
    
    return ChatOpenAI(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        streaming=True
    )


def convert_messages(messages):
    converted = []
    for msg in messages:
        role = msg.get("role")
        content = msg.get("content")
        if role == "user":
            converted.append(HumanMessage(content=content))
        elif role == "assistant":
            converted.append(AIMessage(content=content))
        elif role == "system":
            converted.append(SystemMessage(content=content))
    return converted


def chat_agent_stream(messages, user_input, model_name=None, enable_thinking=False, enable_search=False):
    llm = get_chat_model(model_name)
    
    chat_messages = convert_messages(messages)
    
    system_prompt = """你是一个有帮助的AI助手。请按照以下格式回答：

<think>
这里写下你的思考过程，分析问题、推理步骤等
</think>

这里是你的最终答案

请务必使用 <think> 标签包裹思考过程。"""
    
    if enable_search:
        system_prompt += "\n如果需要，请联网搜索最新信息。"
    
    chat_messages.insert(0, SystemMessage(content=system_prompt))
    chat_messages.append(HumanMessage(content=user_input))
    
    for chunk in llm.stream(chat_messages):
        if chunk.content:
            yield chunk.content
