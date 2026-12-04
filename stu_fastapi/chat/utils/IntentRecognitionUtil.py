# 用于分析用户的问题，输出三分类意图
import json
import os
# 集中管理的意图识别提示词
from common.prompts import INTENT_PROMPT

"""
    意图识别工具：判断用户问题属于 graph / vector / none 三类

    ────────── 三种模型方案（三选一，用哪个就启用哪个，其余注释掉）──────────
    【方案A】本地 Ollama（qwen3.5:0.8b）
        - 优点：免费、不依赖网络
        - 缺点：较慢（实测可能几十秒到几分钟），不赶时间可用
    【方案B】在线 DeepSeek（deepseek-v4-flash）
        - 优点：快、稳定
        - 需要参数：DEEPSEEK_API_KEY（去 https://platform.deepseek.com 注册申请）
    【方案C】在线百炼 DashScope（qwen-flash）
        - 优点：快、用已有的 DASHSCOPE_API_KEY、有免费额度
        - 缺点：占用百炼免费额度

    当前默认启用【方案C】。想切换：注释掉当前方案，取消目标方案的注释即可。
"""


def intent_recognition(question: str):
    # 容错处理：任何异常（模型未启动/连接失败/解析失败）都默认返回 vector，不整个崩
    try:
        # ==================== 方案A：本地 Ollama（慢，免费，不赶时间可用）====================
        # from common.LoadOllamaModel import LoadOllamaModel
        # llm = LoadOllamaModel().ollama_model

        # ==================== 方案B：在线 DeepSeek（快，需 DEEPSEEK_API_KEY）====================
        # 需要参数：DEEPSEEK_API_KEY，去 https://platform.deepseek.com 申请，填到 .env 里
        # from langchain_openai import ChatOpenAI
        # llm = ChatOpenAI(
        #     api_key=os.getenv("DEEPSEEK_API_KEY"),
        #     base_url="https://api.deepseek.com/v1",   # DeepSeek 的 OpenAI 兼容地址
        #     model="deepseek-v4-flash",                # DeepSeek 模型名
        # )

        # ==================== 方案C：在线百炼 DashScope（快，用已有 DASHSCOPE_API_KEY，有免费额度）====================
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(
            api_key=os.getenv("DASHSCOPE_API_KEY"),
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            model="qwen-flash",   # 可换成 qwen-turbo / qwen-plus 等（避开 qwen3.7 / qwen3.8 档）
        )

        rs = llm.invoke([
            {"role": "system", "content": INTENT_PROMPT},
            {"role": "user", "content": f"请解析用户的问题：{question}"}
        ])
        result = json.loads(rs.content)
        intent = result.get('intent', 'vector')
        if intent not in ('graph', 'vector', 'none'):
            intent = 'vector'
        return intent
    except Exception:
        return 'vector'
