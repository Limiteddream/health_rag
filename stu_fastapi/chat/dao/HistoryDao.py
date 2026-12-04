# 历史记录的数据库操作（增删查）
from common.LoadMySQLConn import LoadMySQLConn

# 查询历史记录菜单（每个会话窗口的第一条）
def query_history_menu(usersId):
    conn = LoadMySQLConn().conn
    cursor = conn.cursor()
    # 历史菜单：某用户所有会话窗口的第一条（parent_id=0）
    sql = "SELECT * FROM `history` WHERE parent_id=0 AND users_id=%s ORDER BY history_id DESC;"
    cursor.execute(sql, [usersId])
    results = cursor.fetchall()
    LoadMySQLConn.close_mysql_conn(cursor, conn)
    return results


# 根据会话id查询完整历史对话记录
def query_history_list(historyId):
    conn = LoadMySQLConn().conn
    cursor = conn.cursor()
    #查完整对话：某会话本身 + 该会话下所有子记录
    sql = "SELECT * FROM `history` WHERE history_id=%s or parent_id=%s ORDER BY history_id ASC;"
    cursor.execute(sql, [historyId, historyId])
    results = cursor.fetchall()
    LoadMySQLConn.close_mysql_conn(cursor, conn)
    return results


# 保存对话结果
def save_chat_result(saveResultEntity):
    conn = LoadMySQLConn().conn
    cursor = conn.cursor()
    try:    ##保存：插入一条问答，parent_id 决定归属哪个会话
        sql = "INSERT INTO history VALUES(NULL,%s,%s,%s,%s,now())"
        cursor.execute(sql, [
            saveResultEntity.usersId,
            saveResultEntity.question,
            saveResultEntity.answer,
            saveResultEntity.parentId
        ])
        conn.commit()  # 提交事务
        return cursor.lastrowid  # 返回插入数据的id
    except Exception as e:
        print(e)
        conn.rollback()  #回滚事务
        return 0
    finally:
        LoadMySQLConn.close_mysql_conn(cursor, conn)


# 删除历史记录（删除某会话窗口本身 + 该窗口下所有子记录）
def delete_history(historyId):
    conn = LoadMySQLConn().conn
    cursor = conn.cursor()
    try:
        sql = "DELETE FROM history WHERE history_id=%s OR parent_id=%s"
        cursor.execute(sql, [historyId, historyId])
        conn.commit()  # 提交事务
        return cursor.rowcount  # 返回删除的行数
    except Exception as e:
        print(e)
        conn.rollback()  # 回滚事务
        return 0
    finally:
        LoadMySQLConn.close_mysql_conn(cursor, conn)
