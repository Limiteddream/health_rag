# 账号密码注册 / 登录的数据模型
from pydantic import Field, BaseModel


# 用户注册请求（账号密码 + 昵称）
class UserRegister(BaseModel):
    email: str = Field(..., description="邮箱号（账号）")
    password: str = Field(..., description="密码")
    nickname: str = Field(..., description="昵称")


# 用户密码登录请求
class UserPasswordLogin(BaseModel):
    email: str = Field(..., description="邮箱号（账号）")
    password: str = Field(..., description="密码")
