from chat.service import HistoryService
from fastapi import APIRouter
from chat.entity.SaveResultEntity import SaveResultEntity
# 历史记录的接口（历史菜单、历史详情、保存对话、删除对话）
history_router = APIRouter()

# 查询历史记录菜单
@history_router.get("/queryHistoryMenu/{usersId}")
def query_history_menu(usersId: str):       #某用户的会话窗口,（parent_id=0 的记录）
    return HistoryService.query_history_menu(int(usersId))


# 根据会话id查询完整历史对话记录
@history_router.get("/queryHistoryList/{historyId}")
def query_history_list(historyId: str):     #某个会话的完整对话
    return HistoryService.query_history_list(int(historyId))


# 保存对话结果
@history_router.post("/saveChatResult")
def save_chat_result(saveResultEntity: SaveResultEntity):   #保存一轮问答
    return HistoryService.save_chat_result(saveResultEntity)


# 删除历史记录
@history_router.delete("/deleteHistory/{historyId}")
def delete_history(historyId: str):
    return HistoryService.delete_history(int(historyId))
