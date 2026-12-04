"""
    构建健康饮食营养知识库：
    1、加载 datasets 目录下所有 txt 文档
    2、文本切分（中文分隔符）
    3、向量化
    4、存入 ChromaDB

    注意：
        datasets 目录只放 UTF-8 编码的 .txt 文件。
        扫描版 PDF 请先用 ../ocr_toolkit 工具包转成 txt 再放进来。
        遇到不支持的格式会跳过并提示，不会中断构建。
"""
import os
import re
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

# datasets 目录（项目根目录下）
DATASET_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datasets")


# 加载 datasets 目录下所有 txt 文档
def load_documents():
    docs = []
    if not os.path.isdir(DATASET_DIR):
        print(f"[错误] datasets 目录不存在：{DATASET_DIR}")
        return docs

    for filename in os.listdir(DATASET_DIR):
        path = os.path.join(DATASET_DIR, filename)

        # 只处理 .txt，其他格式跳过并提示（避免误放 PDF/Excel 导致异常）
        if not filename.endswith(".txt"):
            print(f"  [跳过] {filename}：非 txt 格式（扫描版 PDF 请用 ../ocr_toolkit 转换）")
            continue

        # 单个文件读取失败不影响其他文件
        try:
            loader = TextLoader(path, encoding="utf-8")
            file_docs = loader.load()

            # 空文件也跳过，避免产生无意义的知识块
            if not file_docs or not any(d.page_content.strip() for d in file_docs):
                print(f"  [跳过] {filename}：内容为空")
                continue

            docs.extend(file_docs)
            print(f"  [成功] {filename}（{len(file_docs[0].page_content)} 字）")

        except UnicodeDecodeError:
            print(f"  [失败] {filename}：编码不是 UTF-8，请另存为 UTF-8 后重试")
        except Exception as e:
            print(f"  [失败] {filename}：{e}（已跳过，不影响其他文件）")

    return docs


# 文本切分：按标题（## 二级标题）切分，每个小节是一个完整的语义单元
def split_documents(docs, max_chunk_size=400):
    result = []
    for doc in docs:
        text = doc.page_content
        # 按 ## 标题切分（保留标题），每个小节是一个语义单元，不会从中间切断
        sections = re.split(r'\n(?=## )', text)
        for section in sections:
            section = section.strip()
            if not section:
                continue
            # 提取标题（第一个 ## 后面的内容），存到 metadata 便于溯源
            title_match = re.match(r'## (.+)', section)
            title = title_match.group(1).strip() if title_match else '开头'
            # 小节太长时再按句子细分（子块），子块也带上标题元数据（父子块）
            if len(section) > max_chunk_size:
                splitter = RecursiveCharacterTextSplitter(
                    chunk_size=max_chunk_size,
                    chunk_overlap=50,
                    separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""],
                    length_function=len,
                )
                for sub in splitter.split_text(section):
                    result.append(Document(
                        page_content=sub,
                        metadata={**doc.metadata, 'header': title}
                    ))
            else:
                result.append(Document(
                    page_content=section,
                    metadata={**doc.metadata, 'header': title}
                ))
    return result


# 构建知识库
def build():
    docs = load_documents()
    print(f"加载文档 {len(docs)} 个")
    if not docs:
        print("没有可用的 txt 文档，请检查 datasets 目录")
        return

    split_docs = split_documents(docs)
    print(f"切分后共 {len(split_docs)} 块")
    if not split_docs:
        print("切分后没有内容，请检查文档格式")
        return

    # 向量化模型（与 LoadChromaConn 保持一致：CPU + 本地文件）
    embedding = HuggingFaceEmbeddings(
        model_name=os.getenv("EMBEDDING_MODEL"),
        model_kwargs={"device": "cpu", "local_files_only": True},
    )

    # 存入向量数据库
    Chroma.from_documents(
        split_docs,
        embedding,
        persist_directory=os.getenv("CHROMA_DATA_PATH"),
        collection_name=os.getenv("COLLECTION_NAME"),
        collection_metadata={"hnsw:space": "cosine"},
    )
    print("知识库构建完成")


if __name__ == "__main__":
    build()
