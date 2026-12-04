# 健康饮食营养知识助手

## 项目简介

基于 FastAPI、Vue 3 和大语言模型构建的健康饮食营养问答系统，支持用户认证、多轮对话、向量检索、混合检索、Neo4j 知识图谱问答和对话历史管理。

## 技术栈

| 模块 | 技术 |
|---|---|
| 前端 | Vue 3、Vite、Vue Router、Axios、Element Plus |
| 后端 | Python、FastAPI、Uvicorn、JWT |
| AI 与检索 | LangChain、DeepSeek、Ollama、Hugging Face Embeddings、ChromaDB、BM25、RRF、Reranker |
| 数据存储 | MySQL、Redis、Neo4j |

## 系统架构

```text
Vue 3 + Vite
      │
REST / SSE
      │
      ▼
   FastAPI
      │
      ├── 用户认证与历史记录
      ├── 普通 LLM 问答
      ├── 向量检索 + BM25 + RRF + Reranker
      └── GraphRAG → Neo4j
```

## 本地启动

1. 使用 PyCharm 打开项目，创建 Python 虚拟环境并安装 `requirements.txt` 中的依赖。
2. 启动 MySQL、Redis、Neo4j 和所需的大模型服务。
3. 将 `stu_fastapi/.env.example` 复制为 `stu_fastapi/.env`，完成环境配置。
4. 运行 `stu_fastapi/init_db.py`。
5. 运行 `stu_fastapi/build_knowledge_base.py`。
6. 运行 `stu_fastapi/build_knowledge_graph.py`。
7. 运行 `stu_fastapi/main.py`，后端默认端口为 `8000`。
8. 在 `src` 目录安装前端依赖并运行 `npm run dev`，默认访问地址为 `http://localhost:5173`。
