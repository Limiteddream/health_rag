import os
from FlagEmbedding import FlagReranker
from dotenv import load_dotenv
# 加载重排序模型 bge-reranker-large
load_dotenv()


class LoadRerankerModel:
    def __init__(self):
        self.reranker_model = self.load_reranker_model()

    @staticmethod
    def load_reranker_model():
        #重排序模型是 cross-encoder 结构，把「问题+文档」成对输入计算精确相关性分数
        return FlagReranker(
            model_name_or_path=os.getenv("RERANKER_MODEL"),
            use_fp16=True
        )
