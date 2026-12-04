from fastapi import APIRouter
from users.entity.LoginUsers import LoginUsers
from users.entity.UserEntity import UserRegister, UserPasswordLogin
from users.service import UsersService
#登录相关的两个接口
# 子路由
users_router = APIRouter()


# 发送验证码
@users_router.get("/sendCaptcha")
def send_captcha(email: str):
    return UsersService.send_captcha(email)


# 登录
@users_router.post("/login")
def login(user: LoginUsers):
    return UsersService.login(user.email, user.captcha)


# 账号密码注册
@users_router.post("/register")
def register(user: UserRegister):
    return UsersService.register(user.email, user.password, user.nickname)


# 账号密码登录
@users_router.post("/loginByPassword")
def login_by_password(user: UserPasswordLogin):
    return UsersService.login_by_password(user.email, user.password)
