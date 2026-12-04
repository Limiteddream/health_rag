"""
    混合检索工具：向量检索 + BM25 关键词检索，用 RRF（倒数排序融合）融合结果
    向量检索擅长语义匹配，BM25 擅长精确关键词匹配，两者融合检索更准
"""
import jieba
from rank_bm25 import BM25Okapi
from langchain_core.documents import Document
from common.LoadChromaConn import LoadChromaConn

# 停用词表（忽略的语气词、虚词）
STOP_WORDS = set([
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都",
    "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会",
    "着", "没有", "看", "好", "自己", "这", "那", "他", "她", "它", "们",
    "这个", "那个", "什么", "哪", "怎么", "吗", "呢", "吧", "啊", "哦",
    "还", "被", "把", "让", "从", "对", "与", "但", "而", "或", "所",
    "为", "以", "及", "可", "可以", "能", "能够", "应该", "需要", "已经",
    "虽然", "如果", "因为", "所以", "只是", "还是", "不过", "然后",
    "之", "其", "中", "等", "等等", "即", "使", "向", "将", "按", "当",
    "于", "由", "比", "除了", "关于", "以及", "并且", "此外", "另外",
    "过", "着", "来", "去", "做", "作", "像", "如", "如同", "由于",
])


# 分词函数（jieba 分词 + 停用词过滤）
def tokenize(text):
    return [item for item in list(jieba.cut(text)) if item not in STOP_WORDS and len(item.strip()) > 0]
#`jieba.cut(text)`：中文分词，把句子切成词语，返回专供BM25使用的词语列表

# 模块级缓存：BM25 索引和文档列表（首次构建后复用，避免每次请求都重建索引）
_bm25_cache = None  # (bm25对象, bm25_docs列表)


def _get_bm25(vector):
    """获取 BM25 索引和文档列表（带缓存）。知识库重建后需重启后端刷新缓存。"""
    global _bm25_cache
    if _bm25_cache is not None:
        return _bm25_cache
    # 获取所有文档
    all_data = vector.get()
    ids = all_data['ids']
    documents = all_data['documents']
    metadatas = all_data['metadatas']
    #Document LangChain标准文档结构体，page_content文本正文，metadata元数据（来源、页码等），id：文档唯一 ID，RRF依靠id判断是否是同一份文档
    bm25_docs = [Document(id=ids[i], page_content=documents[i], metadata=metadatas[i]) for i in range(len(ids))]
    tokenized_docs = [tokenize(doc) for doc in documents]
    #BM25算法实现，传入所有文档分词后的词列表，构建词频索引；
    bm25 = BM25Okapi(tokenized_docs)
    _bm25_cache = (bm25, bm25_docs)
    return _bm25_cache


# 混合检索：向量检索 + BM25 检索 → RRF 融合
def hybrid_search(question: str, k: int = 10):
    # 向量数据库连接
    vector = LoadChromaConn().conn

    # 1. 向量检索（语义召回）
    vector_docs = vector.as_retriever(search_kwargs={"k": k}).invoke(question)

    # 2. BM25 关键词检索（索引已缓存，避免每次请求都重建）
    bm25, bm25_docs = _get_bm25(vector)
    question_tokens = tokenize(question)
    #一次性计算所有文档针对当前query的BM25相关性分数；
    bm25_scores = bm25.get_scores(question_tokens)
    bm25_top_indices = sorted(range(len(bm25_scores)), key=lambda x: bm25_scores[x], reverse=True)[:k]
    bm25_result_docs = [bm25_docs[i] for i in bm25_top_indices]

    # 3. RRF 融合：rrf = 求和 1/(rank + 60)，相同文档（id相同）分数相加
    scores = {}
    docs = {}
    for rank, doc in enumerate(vector_docs, start=1):#rank单路检索结果名次
        scores[doc.id] = 1 / (rank + 60)    #constant平滑排名权重
        docs[doc.id] = doc
    for rank, doc in enumerate(bm25_result_docs, start=1):
        scores[doc.id] = scores.get(doc.id, 0) + 1 / (rank + 60)
        docs[doc.id] = doc

    # 按 RRF 分数降序返回融合后的文档
    fused = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [docs[doc_id] for doc_id, _ in fused]
