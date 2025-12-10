import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from module_conversation.controller.conversation_controller import conversationController
from config.get_db import get_db


# 使用SQLite内存数据库
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


# 覆盖默认的get_db依赖
async def override_get_db():
    async with AsyncSessionLocal() as session:
        yield session


# 生命周期事件
@asynccontextmanager
async def lifespan(app: FastAPI):
    print('服务器开始启动')
    # 创建数据库表
    try:
        from config.database import Base
        # 导入模型以确保它们被注册到Base.metadata
        from module_conversation.entity.do.conversation_do import Conversation, Message, MessageContent
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print('数据库表创建成功')
    except Exception as e:
        print(f'数据库表创建失败: {e}')
    print('服务器启动成功')
    yield
    await engine.dispose()


# 初始化FastAPI对象
app = FastAPI(
    title='测试会话管理服务',
    description='测试会话管理服务接口文档',
    version='1.0.0',
    lifespan=lifespan,
    root_path=''
)

# 覆盖依赖
app.dependency_overrides[get_db] = override_get_db

# 添加路由
app.include_router(router=conversationController, tags=['会话管理模块'])


# 绕过登录认证
from module_admin.service.login_service import LoginService
from module_admin.entity.vo.user_vo import CurrentUserModel

async def override_get_current_user():
    return CurrentUserModel(
        user_id=1,
        user_name='admin',
        nick_name='管理员',
        email='admin@example.com',
        phonenumber='13800138000',
        sex='1',
        avatar='',
        status='0',
        del_flag='0',
        login_ip='127.0.0.1',
        login_date='2024-01-01 00:00:00',
        create_by='admin',
        create_time='2024-01-01 00:00:00',
        update_by='',
        update_time='',
        remark='管理员',
        permissions=["*:*:*"],
        roles=["admin"],
        user={}
    )

app.dependency_overrides[LoginService.get_current_user] = override_get_current_user


@app.get('/health')
async def health_check():
    return {'status': 'ok', 'message': '服务正常运行'}


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(
        app='test_server:app',
        host='0.0.0.0',
        port=9091,
        reload=True
    )
