"""
    密码哈希工具：用 bcrypt 算法对密码加密和验证
    密码不能明文存储，注册时哈希存储，登录时哈希验证
"""
from passlib.context import CryptContext

# 使用 bcrypt 算法的密码上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# 对明文密码进行哈希处理
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


# 验证明文密码是否与哈希值匹配
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
