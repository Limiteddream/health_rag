import redis
import os
from dotenv import load_dotenv
# 连接 Redis
# 解析.env文件，获取内容，通过os.getenv(key)方法获取值
load_dotenv()

class LoadRedisConn:
    def __init__(self):
        self.conn = self.load_redis_conn()

    # 加载redis连接
    @staticmethod
    def load_redis_conn():
        password = os.getenv('REDIS_PASSWORD')
        # 本机 redis 未设置密码，密码为空时不能传 password 参数（否则会报 AUTH 错误）
        if password:
            return redis.Redis(
                host=os.getenv('REDIS_HOST'),
                port=int(os.getenv('REDIS_PORT')),
                password=password,
                db=int(os.getenv('REDIS_DB')),
                decode_responses=True,
            )
        return redis.Redis(
            host=os.getenv('REDIS_HOST'),
            port=int(os.getenv('REDIS_PORT')),
            db=int(os.getenv('REDIS_DB')),
            decode_responses=True,
        )

    # 关闭redis连接
    @staticmethod
    def close_redis_conn(conn):
        conn.close()
