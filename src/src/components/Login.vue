<template>
    <div class="login-wrapper">
        <div class="login-card">
            <div class="login-header">
                <div class="logo-badge">
                    <span class="logo-dot"></span>
                    营养
                </div>
                <h2 class="login-title">欢迎回来</h2>
                <p class="login-subtitle">{{ mode === 'register' ? '创建一个新账号' : '登录你的账号' }}</p>
            </div>

            <!-- Tab 切换：验证码登录 / 密码登录 / 注册 -->
            <div class="mode-tabs">
                <div class="mode-tab" :class="{active: mode==='captcha'}" @click="mode='captcha'">验证码登录</div>
                <div class="mode-tab" :class="{active: mode==='password'}" @click="mode='password'">密码登录</div>
                <div class="mode-tab" :class="{active: mode==='register'}" @click="mode='register'">注册</div>
            </div>

            <!-- 验证码登录表单 -->
            <div class="login-form" v-if="mode==='captcha'">
                <div class="form-item">
                    <label class="form-label">邮箱号</label>
                    <el-input
                        v-model="email"
                        :disabled="isSend"
                        placeholder="请输入邮箱号"
                        size="large"
                        clearable
                    />
                </div>

                <div class="form-item">
                    <label class="form-label">验证码</label>
                    <el-input
                        v-model="captcha"
                        :disabled="!isSend"
                        placeholder="请输入验证码"
                        size="large"
                    >
                        <template #append>
                            <el-button
                                text
                                :disabled="isSend"
                                @click="sendCaptcha"
                            >发送</el-button>
                        </template>
                    </el-input>
                </div>

                <el-button
                    type="primary"
                    size="large"
                    :disabled="!isSend"
                    @click="login"
                    class="login-button"
                >登录</el-button>
            </div>

            <!-- 密码登录表单 -->
            <div class="login-form" v-if="mode==='password'">
                <div class="form-item">
                    <label class="form-label">邮箱号</label>
                    <el-input v-model="email" placeholder="请输入邮箱号" size="large" clearable />
                </div>

                <div class="form-item">
                    <label class="form-label">密码</label>
                    <el-input v-model="password" type="password" placeholder="请输入密码" size="large" show-password />
                </div>

                <el-button type="primary" size="large" @click="loginByPassword" class="login-button">登录</el-button>
            </div>

            <!-- 注册表单 -->
            <div class="login-form" v-if="mode==='register'">
                <div class="form-item">
                    <label class="form-label">邮箱号</label>
                    <el-input v-model="email" placeholder="请输入邮箱号" size="large" clearable />
                </div>

                <div class="form-item">
                    <label class="form-label">密码</label>
                    <el-input v-model="password" type="password" placeholder="请输入密码" size="large" show-password />
                </div>

                <div class="form-item">
                    <label class="form-label">昵称</label>
                    <el-input v-model="nickname" placeholder="请输入昵称" size="large" clearable />
                </div>

                <el-button type="primary" size="large" @click="register" class="login-button">注册</el-button>
            </div>
        </div>
    </div>
</template>

<script setup>
import {ref, getCurrentInstance} from "vue";
import {useRouter} from "vue-router";
import {ElMessage} from 'element-plus'

// 定义路由对象
let router = new useRouter();

// 获取实例对象 --- 用于访问全局配置中的内容
let proxy = getCurrentInstance().proxy

// 当前模式：captcha=验证码登录, password=密码登录, register=注册
let mode = ref('captcha');
// 定义一个变量控制邮箱号、验证码、发送按钮、登录按钮的显示与隐藏
let isSend = ref(false);
// 邮箱号、验证码、密码、昵称
let email = ref('1489234842@qq.com');
let captcha = ref('');
let password = ref('');
let nickname = ref('');


// 发送验证码
function sendCaptcha() {
    proxy.$axios({ // 使用全局配置中的axios
        url: 'users/sendCaptcha', // 访问的接口地址
        method: 'get', // 设置请求方式
        params: { // get请求的键值对参数
            email: email.value,
        },
    }).then(res => {
        if (res.data.code === 200) {
            isSend.value = true; // 发送成功后锁定邮箱，允许输入验证码
            // 把昵称和用户id存入本地存储
            sessionStorage.setItem('nickname', res.data.data.nickname);
            sessionStorage.setItem('usersId', res.data.data.usersId);
            ElMessage.success('验证码已发送，请查收！');
        } else {
            ElMessage.error(res.data.msg);
        }
    });
}

// 验证码登录
function login() {
    proxy.$axios({ // 发送请求
        url: 'users/login', // 请求路径
        method: 'post', // post请求方式
        data: JSON.stringify({ // JSON.stringify把js对象转json
            email: email.value,
            captcha: captcha.value,
        }), // post请求设置json参数需要用data属性
    }).then(res => { // 处理请求结果
        if (res.data.code === 200) {
            ElMessage.success('登录成功！');
            // 过了多少毫秒执行一次函数
            setTimeout(() => {
                router.push("/chat");
            }, 800)
        } else {
            ElMessage.error(res.data.msg);
        }
    })
}

// 密码登录
function loginByPassword() {
    proxy.$axios({
        url: 'users/loginByPassword',
        method: 'post',
        data: JSON.stringify({
            email: email.value,
            password: password.value,
        }),
    }).then(res => {
        if (res.data.code === 200) {
            // 存昵称、用户id、token
            sessionStorage.setItem('nickname', res.data.data.nickname);
            sessionStorage.setItem('usersId', res.data.data.usersId);
            sessionStorage.setItem('token', res.data.data.access_token);
            ElMessage.success('登录成功！');
            setTimeout(() => router.push("/chat"), 800);
        } else {
            ElMessage.error(res.data.msg);
        }
    });
}

// 注册
function register() {
    proxy.$axios({
        url: 'users/register',
        method: 'post',
        data: JSON.stringify({
            email: email.value,
            password: password.value,
            nickname: nickname.value,
        }),
    }).then(res => {
        if (res.data.code === 200) {
            ElMessage.success('注册成功，请登录！');
            mode.value = 'password';  // 注册成功后切到密码登录
        } else {
            ElMessage.error(res.data.msg);
        }
    });
}


</script>

<style scoped>
/* 主题色变量 */
.login-wrapper {
    --el-color-primary: #5b6ef0;
    --el-color-primary-light-3: #7d8bf4;
    --el-color-primary-light-5: #9aa6f7;
    --el-color-primary-light-7: #bcc3fa;
    --el-color-primary-light-8: #cdd2fb;
    --el-color-primary-light-9: #eef0ff;
    --el-color-primary-dark-2: #4a5bda;
}

.login-wrapper {
    position: fixed;
    inset: 0;
    display: flex;
    overflow: hidden;
    padding: 24px;
    box-sizing: border-box;
    background: linear-gradient(135deg, #5b6ef0 0%, #7b4fd0 50%, #a351c9 100%);
}

.login-wrapper::before,
.login-wrapper::after {
    content: "";
    position: absolute;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.45;
    pointer-events: none;
}

.login-wrapper::before {
    width: 360px;
    height: 360px;
    background: #6dd5ed;
    top: -80px;
    left: -60px;
}

.login-wrapper::after {
    width: 300px;
    height: 300px;
    background: #ff6ec4;
    bottom: -60px;
    right: -40px;
}

.login-card {
    position: relative;
    z-index: 1;
    margin: auto;
    width: 100%;
    max-width: 400px;
    background: #ffffff;
    border-radius: 20px;
    padding: 44px 36px 40px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.22);
}

.login-header {
    text-align: center;
    margin-bottom: 24px;
}

.logo-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 999px;
    background: linear-gradient(135deg, #eef0ff, #f3ecff);
    color: #5b6ef0;
    font-weight: 700;
    font-size: 14px;
    letter-spacing: 1px;
    margin-bottom: 20px;
}

.logo-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #5b6ef0;
    box-shadow: 0 0 0 3px rgba(91, 110, 240, 0.2);
}

.login-title {
    margin: 0 0 8px;
    font-size: 26px;
    font-weight: 700;
    color: #1f2330;
}

.login-subtitle {
    margin: 0;
    font-size: 14px;
    color: #8a8f9c;
}

/* Tab 切换 */
.mode-tabs {
    display: flex;
    margin-bottom: 24px;
    background: #f5f6ff;
    border-radius: 12px;
    padding: 4px;
}

.mode-tab {
    flex: 1;
    text-align: center;
    padding: 10px 0;
    font-size: 14px;
    color: #8a8f9c;
    cursor: pointer;
    border-radius: 9px;
    transition: all 0.2s ease;
}

.mode-tab.active {
    background: #ffffff;
    color: #5b6ef0;
    font-weight: 600;
    box-shadow: 0 2px 6px rgba(91, 110, 240, 0.15);
}

.login-form {
    display: flex;
    flex-direction: column;
    gap: 22px;
}

.form-label {
    display: block;
    margin-bottom: 8px;
    font-size: 14px;
    font-weight: 500;
    color: #33384a;
}

.login-form :deep(.el-input__wrapper) {
    border-radius: 10px;
    padding: 2px 14px;
    box-shadow: 0 0 0 1px #e4e7ed inset;
    transition: box-shadow 0.2s ease;
}

.login-form :deep(.el-input__wrapper.is-focus) {
    box-shadow: 0 0 0 1.5px #5b6ef0 inset;
}

.login-form :deep(.el-input-group__append) {
    border-radius: 0 10px 10px 0;
    background: #f5f6ff;
    border: none;
    box-shadow: none;
}

.login-form :deep(.el-input-group__append .el-button) {
    color: #5b6ef0;
    font-weight: 600;
    padding: 0 16px;
}

.login-button {
    width: 100%;
    height: 46px;
    margin-top: 4px;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 6px;
    border-radius: 10px;
    border: none;
    background-image: linear-gradient(135deg, #5b6ef0 0%, #8a4fd0 100%);
}

.login-button:not(.is-disabled):hover {
    background-image: linear-gradient(135deg, #4a5bda 0%, #7a42c2 100%);
}

.login-button.is-disabled {
    background-image: linear-gradient(135deg, #c0c4d3 0%, #c9c2d6 100%);
    color: #f0f1f5;
}
</style>
