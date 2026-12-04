"""
    构建健康饮食营养知识图谱（graphRAG）：
    在 Neo4j 中创建 食物(Food)-营养素(Nutrient)-疾病(Disease) 节点及其关系

    关系类型：
        (Food)-[:CONTAINS]->(Nutrient)      食物富含某营养素
        (Disease)-[:AVOID]->(Food)          疾病忌食某食物
        (Disease)-[:RECOMMEND]->(Food)      疾病宜食某食物
"""
from common.LoadNeo4jConn import LoadNeo4jConn

# 1. 食物富含营养素：(食物, 营养素)
food_nutrient = [
    ("鸡胸肉", "蛋白质"), ("鸡蛋", "蛋白质"), ("牛奶", "钙"), ("牛奶", "蛋白质"),
    ("三文鱼", "不饱和脂肪酸"), ("苹果", "膳食纤维"), ("香蕉", "钾"),
    ("西兰花", "维生素C"), ("菠菜", "铁"), ("菠菜", "叶酸"),
    ("番茄", "番茄红素"), ("燕麦", "膳食纤维"), ("豆腐", "蛋白质"),
    ("核桃", "不饱和脂肪酸"), ("瘦牛肉", "蛋白质"),
]

# 2. 疾病忌食：(疾病, 忌食食物)
disease_avoid = [
    ("糖尿病", "含糖饮料"), ("糖尿病", "甜点"),
    ("高血压", "高盐食物"), ("高血压", "腌制食品"),
    ("痛风", "动物内脏"), ("痛风", "海鲜"), ("痛风", "啤酒"),
    ("高血脂", "油炸食品"), ("高血脂", "肥肉"),
]

# 3. 疾病宜食：(疾病, 宜食食物)
disease_recommend = [
    ("糖尿病", "全谷物"), ("糖尿病", "绿叶蔬菜"),
    ("高血压", "香蕉"), ("高血压", "菠菜"),
    ("痛风", "新鲜蔬菜"), ("痛风", "牛奶"),
    ("贫血", "瘦红肉"), ("贫血", "动物肝脏"),
]


def build():
    graph = LoadNeo4jConn().graph

    # 1. 创建食物-营养素关系
    for food, nutrient in food_nutrient:
        graph.query("""
            MERGE (f:Food {name: $food})
            MERGE (n:Nutrient {name: $nutrient})
            MERGE (f)-[:CONTAINS]->(n)
        """, params={"food": food, "nutrient": nutrient})

    # 2. 创建疾病-忌食关系
    for disease, food in disease_avoid:
        graph.query("""
            MERGE (d:Disease {name: $disease})
            MERGE (f:Food {name: $food})
            MERGE (d)-[:AVOID]->(f)
        """, params={"disease": disease, "food": food})

    # 3. 创建疾病-宜食关系
    for disease, food in disease_recommend:
        graph.query("""
            MERGE (d:Disease {name: $disease})
            MERGE (f:Food {name: $food})
            MERGE (d)-[:RECOMMEND]->(f)
        """, params={"disease": disease, "food": food})

    # 统计各标签节点数量
    result = graph.query("MATCH (n) RETURN labels(n) AS label, count(n) AS cnt")
    print("图谱节点统计：")
    for row in result:
        print(f"  {row['label']}: {row['cnt']} 个")
    print("营养知识图谱构建完成")


if __name__ == "__main__":
    build()
