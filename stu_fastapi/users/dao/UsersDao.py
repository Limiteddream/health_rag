"""
    这个文件是用来针对于用户模块操作数据库的代码实现
"""
from common.LoadMySQLConn import LoadMySQLConn


# 根据用户的邮箱查询用户信息
def query_users_by_email(email):
    conn = LoadMySQLConn().conn
    cursor = conn.cursor()
    sql = "SELECT * FROM users WHERE email=%s;"
    cursor.execute(sql, [email])
    results = cursor.fetchall()
    LoadMySQLConn.close_mysql_conn(cursor, conn)
    return results


# 注册新用户（插入用户，password 是哈希后的密文）
def register(email, password, nickname):
    conn = LoadMySQLConn().conn
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO users (email, password, nickname, create_time) VALUES (%s, %s, %s, now())"
        cursor.execute(sql, [email, password, nickname])
        conn.commit()  # 提交事务
        return cursor.lastrowid  # 返回新用户的 id
    except Exception as e:
        print(e)
        conn.rollback()  # 回滚事务
        return 0
    finally:
        LoadMySQLConn.close_mysql_conn(cursor, conn)
