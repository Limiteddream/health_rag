"""
    graphRAG 问答工具：基于营养知识图谱（Neo4j）回答问题
    流程：LLM生成Cypher → 查询图数据库 → LLM生成答案
"""
from common.LoadNeo4jConn import LoadNeo4jConn
from common.LoadLLMModel import LoadLLMModel
# langchain提供的知识图谱问答链
from langchain_neo4j import GraphCypherQAChain
from langchain_core.prompts import PromptTemplate
# 集中管理的提示词
from common.prompts import GRAPH_CYPHER_PROMPT, GRAPH_QA_PROMPT


def graph_ask(question: str):
    """
        graphRAG 问答，返回生成器
    """
    # 大模型对象
    llm = LoadLLMModel().llm
    # 图数据库连接对象
    graph = LoadNeo4jConn().graph

    # 构造提示词对象（生成 Cypher 的提示词需要 schema、question 两个参数）
    cypher_prompt = PromptTemplate(
        template=GRAPH_CYPHER_PROMPT,
        input_variables=["schema", "question"],
    )
    # 生成回答的提示词需要 context、question 两个参数
    qa_prompt = PromptTemplate(
        template=GRAPH_QA_PROMPT,
        input_variables=["context", "question"],
    )

    # langchain 提供的知识图谱问答链
    qa_chain = GraphCypherQAChain.from_llm(
        # neo4j的连接对象
        graph=graph,
        # 大模型对象：生成cql和生成回答用同一个模型
        llm=llm,
        # 生成cypher语句的提示词
        cypher_prompt=cypher_prompt,
        # 生成回答的提示词
        qa_prompt=qa_prompt,
        # 允许危险请求
        allow_dangerous_requests=True
    )
    # 执行问答
    result = qa_chain.invoke({"query": question})
    yield result["result"]

