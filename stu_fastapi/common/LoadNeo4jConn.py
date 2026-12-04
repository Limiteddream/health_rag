import os
from dotenv import load_dotenv
from langchain_neo4j import Neo4jGraph

# 连接 Neo4j 图数据库
load_dotenv()


class LoadNeo4jConn:
    def __init__(self):
        self.graph = self.load_neo4j_conn()

    # 加载 neo4j 图数据库连接对象
    @staticmethod
    def load_neo4j_conn():
        return Neo4jGraph(
            url=os.getenv("NEO4J_URL"),
            username=os.getenv("NEO4J_USER"),
            password=os.getenv("NEO4J_PASSWORD"),
            database=os.getenv("NEO4J_DATABASE"),
        )
