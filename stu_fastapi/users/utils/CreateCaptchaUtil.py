"""
    验证码生成工具：只考虑数字验证码的生成
"""
import random


class CreateCaptchaUtil:
    def __init__(self):
        self.code = self.create_captcha()  # 验证码

    # 生成验证码
    @staticmethod
    def create_captcha():
        code = ""
        for i in range(4):
            code += str(int(random.random() * 10))
        return code
