"""
    三元组自动抽取：用大模型从营养文本中抽取 (头实体, 关系, 尾实体)
    输出 JSON 数组，可灌入 Neo4j 构建知识图谱

    实体类型：Food（食物）、Nutrient（营养素）、Disease（疾病）
    关系类型：
        CONTAINS  ：食物富含营养素
        AVOID     ：疾病忌食食物
        RECOMMEND ：疾病宜食食物
"""
import os
import json
from common.LoadLLMModel import LoadLLMModel

# 三元组抽取的提示词
EXTRACT_PROMPT = """你是三元组抽取专家。从给定的营养文本中抽取三元组（头实体, 关系, 尾实体）。

实体类型（只能从这三类里选）：
- Food：食物（如 鸡胸肉、牛奶、苹果、含糖饮料）
- Nutrient：营养素（如 蛋白质、钙、维生素C、膳食纤维）
- Disease：疾病（如 糖尿病、高血压、痛风）

关系类型（只能从这三类里选）：
- CONTAINS：食物富含某营养素
- AVOID：疾病忌食某食物
- RECOMMEND：疾病宜食某食物

要求：
- 只抽取文本中明确提到的三元组，不要编造
- 只输出 JSON 数组，不要任何解释文字，不要 markdown 代码块

输出格式示例：
[
    {{"head": "鸡胸肉", "relation": "CONTAINS", "tail": "蛋白质"}},
    {{"head": "糖尿病", "relation": "AVOID", "tail": "甜点"}}
]

待抽取的文本：
{text}
"""


def extract_triplets(text: str) -> list:
    """用大模型从文本抽取三元组，返回 list[dict]"""
    llm = LoadLLMModel().llm
    rs = llm.invoke(EXTRACT_PROMPT.format(text=text))
    # 清理可能的 markdown 代码块标记
    content = rs.content.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(content)
    except Exception as e:
        print(f"JSON 解析失败：{e}")
        print(f"原始输出：{content}")
        return []


def extract_from_file(filepath: str) -> list:
    """从单个文件抽取所有三元组（按段落切分后逐段抽取）"""
    with open(filepath, encoding="utf-8") as f:
        text = f.read()
    # 按段落切分（每个 ## 小节是一段），逐段抽取
    all_triplets = []
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    for p in paragraphs:
        if len(p) < 10:  # 跳过太短的段落
            continue
        triplets = extract_triplets(p)
        all_triplets.extend(triplets)
    return all_triplets


if __name__ == "__main__":
    # 测试：抽取"疾病饮食宜忌"文件的三元组
    dataset_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datasets")
    filepath = os.path.join(dataset_dir, "疾病饮食宜忌.txt")
    triplets = extract_from_file(filepath)
    print(f"共抽取 {len(triplets)} 个三元组：")
    for t in triplets:
        print(f"  {t.get('head')} -{t.get('relation')}-> {t.get('tail')}")
