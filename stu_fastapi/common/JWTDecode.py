"""
    JWT 依赖注入：从请求头自动解析 JWT 并获取当前用户
    用法：在接口函数参数里加 current_user: dict = Depends(get_current_user)
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from common.JWTUtil import decode_access_token

# 定义 OAuth2 令牌获取端点，FastAPI 会自动从请求头 Authorization: Bearer <token> 提取令牌
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")


# 从 JWT 令牌中获取当前登录用户
def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    # 认证失败异常
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # 解码令牌
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    # 提取用户 id
    user_id = payload.get("user_id")
    if user_id is None:
        raise credentials_exception
    return {"user_id": user_id, "role_name": payload.get("role_name")}


# 角色权限控制：工厂函数，收角色 → 返回鉴权依赖
def require_role(*allowed_roles: str):
    def checker(current_user: dict = Depends(get_current_user)):
        if current_user.get("role_name") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无访问权限",
            )
        return current_user
    return checker
