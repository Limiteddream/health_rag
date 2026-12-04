"""
    JWT 令牌工具：创建和解析 JWT 访问令牌
"""
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
import os
from dotenv import load_dotenv

load_dotenv()


# 创建 JWT 访问令牌（data 是要编码的用户信息，如 user_id、role_name）
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    # 设置过期时间
    expire = datetime.now(timezone.utc) + timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")))
    # 必须加 exp（过期时间）、iat（签发时间）
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    # 编码生成 token
    return jwt.encode(to_encode, os.getenv("SECRET_KEY"), algorithm=os.getenv("ALGORITHM"))


# 解析并验证 JWT 令牌，验证失败返回 None
def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=[os.getenv("ALGORITHM")])
        return payload
    except JWTError:
        return None
