# 用于接收登录的数据的类
from pydantic import Field, BaseModel
#登录请求的数据模型（email + captcha）

class LoginUsers(BaseModel):
    # 邮箱号
    email: str = Field(..., description="邮箱号")
    # 验证码
    captcha: str = Field(..., description="验证码")
