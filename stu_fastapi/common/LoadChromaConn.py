from langchain_chroma import Chroma
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
#加载向量化模型 + 连接向量数据库 ChromaDB
load_dotenv()


class LoadChromaConn:
    def __init__(self):
        # 加载向量化模型
        self.embedding_model = self.load_embedding_model()
        self.conn = self.load_chroma_conn()

    # 加载向量化模型
    @staticmethod
    def load_embedding_model():
        return HuggingFaceEmbeddings(
            model_name=os.getenv("EMBEDDING_MODEL"),
            model_kwargs={
                "device": "cpu",  # 本机未安装 GPU 版 pytorch，使用 CPU 计算
                "local_files_only": True,
            },
        )

    # 加载向量数据库连接对象
    def load_chroma_conn(self):
        return Chroma(
            persist_directory=os.getenv("CHROMA_DATA_PATH"),
            collection_name=os.getenv("COLLECTION_NAME"),
            embedding_function=self.embedding_model,
            collection_metadata={"hnsw:space": "cosine"}# 指定余弦相似度检索
        )
