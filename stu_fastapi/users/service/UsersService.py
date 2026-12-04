"""
    这个文件是用来针对于用户模块的业务处理代码实现
"""
import os

from users.dao import UsersDao
# 导入邮件发送需要的类
from email.mime.text import MIMEText
import smtplib
# 验证码生成工具
from users.utils.CreateCaptchaUtil import CreateCaptchaUtil
# redisX
from common.LoadRedisConn import LoadRedisConn
# 密码哈希
from common.PasswordEncryptionUtil import hash_password, verify_password
# JWT 令牌
from common.JWTUtil import create_access_token

#登录业务逻辑（发邮件 + 验证码校验）
# 发送验证码
def send_captcha(email):
    # 1、通过邮箱先获取到对应的数据
    results = UsersDao.query_users_by_email(email)
    # 2、根据查询的结果判定是否满足登录的条件 --- 未注册不允许登录
    if len(results) == 0:
        return {
            "code": 500,
            "msg": "邮箱未注册",
            "data": None
        }
    # 3、创建邮件对象
    send_email = os.getenv("SEND_EMAIL")  # 发件人信息
    send_email_code = os.getenv("SEND_EMAIL_CODE")  # 授权码信息
    subject = "欢迎使用健康饮食营养助手"  # 邮件的主题
    code = CreateCaptchaUtil().code
    content = f"你本次登录的验证码是：{code},过期时间为60s"
    message = MIMEText(content, "plain", "utf-8")  # 通过content创建邮件对象
    message["From"] = send_email
    message["To"] = email
    message["Subject"] = subject
    # 4、连接QQ邮箱服务器
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT"))
    smtp = smtplib.SMTP(smtp_server, smtp_port)
    smtp.starttls()  # 启动TLS加密
    smtp.login(send_email, send_email_code)  # 校验发件人信息
    smtp.sendmail(send_email, email, message.as_string())  # 发送邮件
    smtp.quit()
    # 5、把验证码存入redis中
    try:
        redis_conn = LoadRedisConn.load_redis_conn()
        redis_conn.setex(email, 60, code)  # key为email，value为code，60s后过期
        LoadRedisConn.close_redis_conn(redis_conn)
        return {
            "code": 200,
            "msg": "验证码已发送",
            "data": {
                "nickname": results[0]['nickname'],
                "usersId": results[0]['users_id']
            }
        }
    except Exception as e:
        print(f"验证码发送失败：{e}")
        return {
            "code": 500,
            "msg": "验证码发送失败",
            "data": None
        }


# 登录
def login(email, captcha):
    # 先通过email在redis中取值，然后判定，没有值就表示验证码过期
    redis_conn = LoadRedisConn.load_redis_conn()
    redis_captcha = redis_conn.get(email)
    if not redis_captcha:  # 验证码不存在
        return {
            "code": 500,
            "msg": "验证码已过期",
            "data": None
        }
    # 把redis中取出来的验证码和用户输入的验证码进行比较
    if redis_captcha == captcha:
        return {
            "code": 200,
            "msg": "登录成功",
            "data": None
        }
    return {
        "code": 500,
        "msg": "验证码错误",
        "data": None
    }


# 账号密码注册
def register(email, password, nickname):
    # 检查邮箱是否已注册
    results = UsersDao.query_users_by_email(email)
    if len(results) > 0:
        return {
            "code": 500,
            "msg": "邮箱已注册",
            "data": None
        }
    # 密码哈希后存储（不存明文）
    hashed_password = hash_password(password)
    users_id = UsersDao.register(email, hashed_password, nickname)
    if users_id > 0:
        return {
            "code": 200,
            "msg": "注册成功",
            "data": users_id
        }
    return {
        "code": 500,
        "msg": "注册失败",
        "data": None
    }


# 账号密码登录
def login_by_password(email, password):
    # 查用户
    results = UsersDao.query_users_by_email(email)
    if len(results) == 0:
        return {
            "code": 500,
            "msg": "邮箱未注册",
            "data": None
        }
    user = results[0]
    # 验证密码（明文和哈希比对）
    if not verify_password(password, user['password']):
        return {
            "code": 500,
            "msg": "密码错误",
            "data": None
        }
    # 生成 JWT 令牌
    access_token = create_access_token({"user_id": user['users_id'], "role_name": "user"})
    return {
        "code": 200,
        "msg": "登录成功",
        "data": {
            "access_token": access_token,
            "token_type": "bearer",
            "nickname": user['nickname'],
            "usersId": user['users_id']
        }
    }
