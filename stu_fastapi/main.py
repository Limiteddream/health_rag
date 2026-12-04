from fastapi import FastAPI
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # yield之前的代码在启动项目的时候就执行了
    print("健康饮食营养助手服务启动成功")
    yield
    # yield之后的代码在关闭项目的时候就执行了
    print("健康饮食营养助手服务已关闭")

#创建一个fastApi应用程序
app = FastAPI(lifespan=lifespan)

# 跨域配置          解决浏览器的跨域请求拦截
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://localhost:5173"],  # 允许前端来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册子路由
from users.controller.UsersController import users_router
app.include_router(users_router, prefix="/users", tags=["users"])

from chat.controller.ChatController import chat_router
app.include_router(chat_router, prefix="/chat", tags=["chat"])

from chat.controller.HistoryController import history_router
app.include_router(history_router, prefix="/history", tags=["history"])


# 启动服务器的配置
if __name__ == '__main__':
    import uvicorn

    uvicorn.run(
        app,
        host="localhost",
        port=8000,
        reload=False,
    )
