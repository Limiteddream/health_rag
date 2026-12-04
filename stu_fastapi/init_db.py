"""
    初始化数据库：
    1、创建 health_nutrition 数据库
    2、创建 users、history 两张表
    3、插入一个测试用户
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

HOST = os.getenv("MYSQL_HOST")
PORT = int(os.getenv("MYSQL_PORT"))
USER = os.getenv("MYSQL_USER")
PASSWORD = os.getenv("MYSQL_PASSWORD")
DATABASE = os.getenv("MYSQL_DATABASE")


# 创建数据库（此时还不能指定 database，因为库还不存在）
def create_database():
    con = pymysql.connect(host=HOST, port=PORT, user=USER, password=PASSWORD, charset="utf8mb4")
    cur = con.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {DATABASE} DEFAULT CHARACTER SET utf8mb4;")
    cur.close()
    con.close()
    print(f"数据库 {DATABASE} 创建成功")


# 创建表
def create_tables():
    #建立 Python 和 MySQL 的连接，返回连接对象 `con`
    con = pymysql.connect(host=HOST, port=PORT, user=USER, password=PASSWORD,
                          database=DATABASE, charset="utf8mb4")
    #创建游标 cur，执行 SQL
    cur = con.cursor()

    # 用户表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS `users` (
          `users_id` int NOT NULL AUTO_INCREMENT COMMENT '主键自增',
          `email` varchar(255) DEFAULT NULL COMMENT '邮箱号=账号',
          `password` varchar(255) DEFAULT NULL COMMENT '密码',
          `nickname` varchar(255) DEFAULT NULL COMMENT '昵称',
          `create_time` datetime DEFAULT NULL COMMENT '注册时间',
          PRIMARY KEY (`users_id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)

    # 历史记录表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS `history` (
          `history_id` int NOT NULL AUTO_INCREMENT COMMENT '主键自增',
          `users_id` int DEFAULT NULL COMMENT '所属用户id',
          `question` text COMMENT '用户问题',
          `answer` text COMMENT 'AI回答',
          `parent_id` int DEFAULT 0 COMMENT '0=新对话窗口，否则=所属窗口history_id',
          `create_time` datetime DEFAULT NULL COMMENT '创建时间',
          PRIMARY KEY (`history_id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)

    con.commit()    #提交事务，必须 commit 才会持久化写入数据库
    cur.close()
    con.close()
    print("users、history 两张表创建成功")


# 插入测试用户
def insert_test_user():
    con = pymysql.connect(host=HOST, port=PORT, user=USER, password=PASSWORD,
                          database=DATABASE, charset="utf8mb4")
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM users WHERE email=%s;", ["test@qq.com"])
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO users (email, password, nickname, create_time) VALUES (%s,%s,%s,now());",
            ["test@qq.com", "123456", "老大"]
        )
        con.commit()
        print("测试用户插入成功：test@qq.com / 123456 / 昵称=老大")
    else:
        print("测试用户已存在，跳过")
    cur.close()
    con.close()


if __name__ == "__main__":
    create_database()
    create_tables()
    insert_test_user()
    print("初始化完成")
