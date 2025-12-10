import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from module_conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_conversation.entity.vo.conversation_vo import (
    AddConversationModel,
    AddMessageModel,
    MessageContentModel,
)


@pytest.mark.asyncio
async def test_add_conversation(async_client: AsyncClient, async_db: AsyncSession, test_user_token):
    """测试新增会话"""
    # 准备测试数据
    add_conversation = AddConversationModel(
        title="测试会话",
        remark="这是一个测试会话"
    )

    # 发送请求
    response = await async_client.post(
        "/conversation",
        json=add_conversation.model_dump(),
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["message"] == "新增会话成功"


@pytest.mark.asyncio
async def test_get_conversation_list(async_client: AsyncClient, async_db: AsyncSession, test_user_token, test_conversation):
    """测试获取会话列表"""
    # 发送请求
    response = await async_client.get(
        "/conversation/list",
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["data"]["total"] >= 1
    assert response.json()["data"]["rows"][0]["title"] == "测试会话"


@pytest.mark.asyncio
async def test_get_conversation_detail(async_client: AsyncClient, async_db: AsyncSession, test_user_token, test_conversation):
    """测试获取会话详情"""
    # 发送请求
    response = await async_client.get(
        f"/conversation/{test_conversation.conversation_id}",
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["data"]["conversation_id"] == test_conversation.conversation_id
    assert response.json()["data"]["title"] == "测试会话"


@pytest.mark.asyncio
async def test_edit_conversation(async_client: AsyncClient, async_db: AsyncSession, test_user_token, test_conversation):
    """测试编辑会话"""
    # 准备测试数据
    edit_data = {
        "conversation_id": test_conversation.conversation_id,
        "title": "修改后的会话标题",
        "status": "1"
    }

    # 发送请求
    response = await async_client.put(
        "/conversation",
        json=edit_data,
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["message"] == "编辑会话成功"


@pytest.mark.asyncio
async def test_add_message(async_client: AsyncClient, async_db: AsyncSession, test_user_token, test_conversation):
    """测试新增消息"""
    # 准备测试数据
    add_message = AddMessageModel(
        conversation_id=test_conversation.conversation_id,
        role="user",
        contents=[
            MessageContentModel(
                content_type="text",
                text="你好，请问有什么可以帮你的？"
            )
        ]
    )

    # 发送请求
    response = await async_client.post(
        "/conversation/message",
        json=add_message.model_dump(),
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["message"] == "新增消息成功"


@pytest.mark.asyncio
async def test_get_message_list(async_client: AsyncClient, async_db: AsyncSession, test_user_token, test_conversation, test_message):
    """测试获取消息列表"""
    # 发送请求
    response = await async_client.get(
        f"/conversation/message/list?conversation_id={test_conversation.conversation_id}",
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["data"]["total"] >= 1


@pytest.mark.asyncio
async def test_delete_message(async_client: AsyncClient, async_db: AsyncSession, test_user_token, test_message):
    """测试删除消息"""
    # 准备测试数据
    delete_data = {
        "message_ids": [test_message.message_id]
    }

    # 发送请求
    response = await async_client.delete(
        "/conversation/message",
        json=delete_data,
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["message"] == "成功删除1条消息"


@pytest.mark.asyncio
async def test_delete_conversation(async_client: AsyncClient, async_db: AsyncSession, test_user_token, test_conversation):
    """测试删除会话"""
    # 准备测试数据
    delete_data = {
        "conversation_ids": [test_conversation.conversation_id]
    }

    # 发送请求
    response = await async_client.delete(
        "/conversation",
        json=delete_data,
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # 断言结果
    assert response.status_code == 200
    assert response.json()["message"] == "成功删除1个会话"


# 测试夹具
@pytest.fixture
async def test_conversation(async_db: AsyncSession, test_user):
    """创建测试会话"""
    conversation = Conversation(
        user_id=test_user.user_id,
        title="测试会话",
        status="0",
        create_by="test",
        update_by="test"
    )
    async_db.add(conversation)
    await async_db.commit()
    await async_db.refresh(conversation)
    yield conversation
    # 清理
    await async_db.delete(conversation)
    await async_db.commit()


@pytest.fixture
async def test_message(async_db: AsyncSession, test_conversation):
    """创建测试消息"""
    message = Message(
        conversation_id=test_conversation.conversation_id,
        role="user",
        seq=1
    )
    async_db.add(message)
    await async_db.commit()
    await async_db.refresh(message)

    # 添加消息内容
    content = MessageContent(
        message_id=message.message_id,
        content_type="text",
        text="测试消息",
        seq=1
    )
    async_db.add(content)
    await async_db.commit()

    yield message
    # 清理
    await async_db.delete(message)
    await async_db.commit()