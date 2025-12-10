import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app import app
from config.database import Base
from config.get_db import get_db
from module_admin.entity.do.user_do import User
from utils.pwd_util import get_password_hash
from utils.response_util import create_access_token


# 测试数据库配置
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """创建全局事件循环"""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def async_engine():
    """创建测试数据库引擎"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    yield engine
    await engine.dispose()


@pytest.fixture(scope="session")
async def create_database(async_engine):
    """创建测试数据库表"""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def async_db(async_engine, create_database):
    """创建异步数据库会话"""
    async_session = sessionmaker(
        async_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session
        await session.rollback()


@pytest.fixture(scope="function")
async def test_user(async_db: AsyncSession):
    """创建测试用户"""
    user = User(
        user_name="test_user",
        nick_name="测试用户",
        email="test@example.com",
        phonenumber="13800138000",
        password=get_password_hash("123456"),
        status="0",
        create_by="test",
        update_by="test"
    )
    async_db.add(user)
    await async_db.commit()
    await async_db.refresh(user)
    yield user
    await async_db.delete(user)
    await async_db.commit()


@pytest.fixture(scope="function")
def test_user_token(test_user):
    """创建测试用户令牌"""
    access_token = create_access_token(data={"sub": test_user.user_name, "user_id": test_user.user_id})
    return access_token


@pytest.fixture(scope="function")
async def async_client(async_db):
    """创建异步HTTP客户端"""
    def override_get_db():
        return async_db

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
