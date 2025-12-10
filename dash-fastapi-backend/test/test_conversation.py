import sys
import os
# 设置测试环境变量跳过日志记录逻辑
os.environ['TESTING'] = 'True'
# 处理命令行参数，避免与pytest参数冲突
sys.argv = [sys.argv[0]]

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from sqlalchemy.util.concurrency import greenlet_spawn
from app import app
from config.database import Base
from config.get_db import get_db
from module_conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_admin.entity.do.user_do import SysUser
from module_admin.service.user_service import UserService
from module_admin.entity.vo.login_vo import UserLogin
from module_admin.entity.vo.user_vo import CurrentUserModel, UserModel

# 使用LoginService中已有的测试token处理逻辑，不需要mock

# 测试数据库配置
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./test.db"
async_engine = create_async_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=async_engine, class_=AsyncSession)

# 全局变量
client = None
token = None
test_user_id = 1
test_conversation_id = None
test_message_id = None

async def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        await db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest_asyncio.fixture(scope="module", autouse=True)
async def setup_database():
    """初始化测试数据库，绕过登录验证"""
    # 模拟Redis连接直接返回合法token通过校验
    class MockRedis:
        async def get(self, key):
            return "test-skip-login-token"
        async def set(self, key, value, ex=None):
            pass
    app.state.redis = MockRedis()
    
    # 创建所有表
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 创建测试用户
    db = TestingSessionLocal()
    test_user = SysUser(
        user_name="test_user",
        nick_name="测试用户",
        password="test_password",
        status="0"
    )
    db.add(test_user)
    await db.commit()
    await db.refresh(test_user)
    await db.close()
    
    yield
    
    # 清理数据库
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture(scope="module")
async def async_client():
    """创建异步测试客户端"""
    client = AsyncClient(app=app, base_url="http://test")
    yield client
    await client.aclose()

import pytest

class TestConversation:
    """会话管理测试类"""
    
    @pytest.mark.asyncio
    async def test_create_conversation(self, async_client):
        """测试创建会话"""
        global test_conversation_id
        
        conversation_data = {
            "title": "测试会话",
            "model": "gpt-3.5-turbo",
            "temperature": 0.7
        }
        
        response = await async_client.post(
            "/conversation",
            json=conversation_data,
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        # assert response.status_code == 200
        response_data = response.json()
        assert response.status_code == 200
        assert response_data["code"] == 200
        assert response_data["msg"] == "新增会话成功"
        assert "conversation_id" in response_data["data"]
        test_conversation_id = response_data["data"]["conversation_id"]
        assert test_conversation_id is not None, "未能获取到conversation_id"
    
    @pytest.mark.asyncio
    async def test_get_conversation_list(self, async_client):
        """测试查询会话列表"""
        params = {
            "user_id": test_user_id,
            "page_num": 1,
            "page_size": 10
        }
        
        response = await async_client.get(
            "/conversation/list",
            params=params,
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"
        assert len(response_data["data"]["rows"]) > 0
    
    @pytest.mark.asyncio
    async def test_get_conversation_detail(self, async_client):
        """测试查询会话详情"""
        response = await async_client.get(
            f"/conversation/detail/{test_conversation_id}",
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"
        assert response_data["data"]["conversation_id"] == test_conversation_id
    
    @pytest.mark.asyncio
    async def test_update_conversation(self, async_client):
        """测试更新会话"""
        update_data = {
            "conversation_id": test_conversation_id,
            "title": "更新后的测试会话",
            "status": "1",
            "remark": "这是更新后的测试会话"
        }
        
        response = await async_client.put(
            "/conversation",
            json=update_data,
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"

class TestMessage:
    """消息管理测试类"""
    
    @pytest.mark.asyncio
    async def test_create_message(self, async_client):
        """测试创建消息"""
        global test_message_id
        
        message_data = {
            "conversation_id": test_conversation_id,
            "role": "user",
            "content": "你好",
            "content_type": "text"
        }
        
        response = await async_client.post(
            "/conversation/message",
            json=message_data,
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"
        test_message_id = response_data["data"]["message_id"]
    
    @pytest.mark.asyncio
    async def test_get_message_list(self, async_client):
        """测试查询消息列表"""
        params = {
            "conversation_id": test_conversation_id,
            "page_num": 1,
            "page_size": 10
        }
        
        response = await async_client.get(
            "/conversation/message/list",
            params=params,
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"
        assert len(response_data["data"]["rows"]) > 0
    
    @pytest.mark.asyncio
    async def test_get_message_detail(self, async_client):
        """测试查询消息详情"""
        response = await async_client.get(
            f"/conversation/message/detail/{test_message_id}",
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"
        assert response_data["data"]["message_id"] == test_message_id
    
    @pytest.mark.asyncio
    async def test_update_message(self, async_client):
        """测试更新消息"""
        update_data = {
            "message_id": test_message_id,
            "content": "更新后的你好"
        }
        
        response = await async_client.put(
            "/conversation/message",
            json=update_data,
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"
    
    @pytest.mark.asyncio
    async def test_delete_message(self, async_client):
        # 删除消息
        response = await async_client.request(
            "DELETE",
            "/conversation/message",
            json={"message_id": [test_message_id]},
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"
    
    @pytest.mark.asyncio
    async def test_delete_conversation(self, async_client):
        # 删除会话
        response = await async_client.request(
            "DELETE",
            "/conversation",
            json={"conversation_id": [test_conversation_id]},
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["msg"] == "成功"

if __name__ == "__main__":
    pytest.main(["-v", "test_conversation.py"])
