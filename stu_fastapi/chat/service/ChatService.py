# 向量数据库
from common.LoadChromaConn import LoadChromaConn
# 提示词
from langchain_core.prompts import PromptTemplate
# 构造链的工具
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
# 重排序模型
from common.LoadRerankerModel import LoadRerankerModel
# 打印工具
from chat.utils.PrintLogUtil import print_log
# 大模型
from common.LoadLLMModel import LoadLLMModel
# 输出解析器
from langchain_core.output_parsers import StrOutputParser
# 意图识别
from chat.utils.IntentRecognitionUtil import intent_recognition
# graphRAG 问答
from chat.utils.GraphRagUtil import graph_ask
# 混合检索（向量+BM25+RRF）
from chat.utils.HybridSearchUtil import hybrid_search
# 查询某个窗口的对话记录信息
from chat.dao import HistoryDao
# 集中管理的提示词
from common.prompts import NONE_PROMPT, VECTOR_QA_PROMPT
#聊天核心业务，实现三分类分流 + 向量 RAG + graphRAG，重排序构建qa链

# 聊天
def chat(question: str, historyId: int):
    # 大模型对象
    llm = LoadLLMModel().llm
    # 基于historyId获取到当前对话窗口的对话记录信息（作为多轮对话的上下文）
    history_data = HistoryDao.query_history_list(historyId)
    history_list = []  # 没有做任何处理的历史记录
    for item in history_data:
        history_list.append(
            {"role": "user", "content": item["question"]}
        )
        history_list.append(
            {"role": "assistant", "content": item["answer"]}
        )
    # 多轮上下文窗口限制：只保留最近 5 轮对话（10 条消息），避免历史过长导致 token 爆炸、响应变慢
    MAX_HISTORY_ROUNDS = 5
    if len(history_list) > MAX_HISTORY_ROUNDS * 2:
        history_list = history_list[-(MAX_HISTORY_ROUNDS * 2):]

    # 添加意图识别操作：区分当前问题走 graphRAG / 向量RAG / 直接回答
    intent = intent_recognition(question)
    if intent == "none":
        # 饮食营养不相关问题：直接基于内部知识 + 历史记录回答
        prompt = NONE_PROMPT.format(history_list=history_list, question=question)
        for chunk in llm.stream(prompt):
            if chunk.content:
                yield chunk.content
    elif intent == "graph":
        # 图谱关系类问题：走 graphRAG（查 Neo4j 知识图谱）
        for chunk in graph_ask(question):
            yield chunk
    else:
        # 营养知识类问题：走向量RAG检索（混合检索：向量+BM25+RRF）
        # 重排序模型对象
        reranker_model = LoadRerankerModel().reranker_model
        # 提示词（来自集中管理的 prompts）
        prompt = PromptTemplate(template=VECTOR_QA_PROMPT, input_variables=["history", "context", "question"])

        # 重排序：对召回的文档按问题相关性精排，取前3个
        def reranker_util(docs):
            # 打印召回的结果
            print_log(title="召回的结果", docs=docs)
            print("===========================================")
            # 构造问题-文档对
            data = []
            for doc in docs:
                data.append(
                    (question, doc.page_content)
                )
            reranker_scores = reranker_model.compute_score(data)
            # 按分数排序，取前3
            index_docs = [i for i in range(len(reranker_scores))]
            reranker_docs = [docs[i] for i in sorted(index_docs, key=lambda x: reranker_scores[x], reverse=True)][:3]
            print_log(title="重排序的结果", docs=reranker_docs)
            # 给文档加编号，便于模型在回答中标注引用来源 [片段n]
            for i, doc in enumerate(reranker_docs, start=1):
                doc.page_content = f"[片段{i}] {doc.page_content}"
            return reranker_docs

        # 构造qa链
        qa_chain = (
            RunnableParallel({  # 并行计算
                "history": RunnableLambda(lambda _: history_list),
                "context": RunnableLambda(lambda _: hybrid_search(question)) | RunnableLambda(reranker_util),
                "question": RunnablePassthrough()
            })
            | prompt
            | llm
            | StrOutputParser() #转字符串
        )
        # 执行
        for chunk in qa_chain.stream(question):
            if chunk:
                yield chunk





