import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from httpx import AsyncClient
from fastapi import FastAPI
from module_conversation.controller.conversation_controller import conversationController


# 创建测试用的FastAPI应用
app = FastAPI()
app.include_router(conversationController, prefix="/conversation")


async def test_all_conversation_features():
    """测试所有会话管理功能"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        print("=== 开始测试会话管理模块 ===\n")
        
        # 1. 测试新增会话
        print("1. 测试新增会话接口")
        try:
            add_response = await client.post(
                "/conversation",
                json={"title": "测试会话", "remark": "这是一个测试会话"},
                headers={"Authorization": "Bearer test_token"}
            )
            print(f"   状态码: {add_response.status_code}")
            print(f"   响应: {add_response.json()}")
        except Exception as e:
            print(f"   错误: {e}")
        
        print("\n2. 测试获取会话列表接口")
        try:
            list_response = await client.get(
                "/conversation/list",
                headers={"Authorization": "Bearer test_token"}
            )
            print(f"   状态码: {list_response.status_code}")
            print(f"   响应: {list_response.json()}")
        except Exception as e:
            print(f"   错误: {e}")
        
        print("\n3. 测试新增消息接口")
        try:
            add_msg_response = await client.post(
                "/conversation/message",
                json={
                    "conversation_id": "test_id",
                    "role": "user",
                    "contents": [{"content_type": "text", "text": "你好，请问有什么可以帮你的？"}]
                },
                headers={"Authorization": "Bearer test_token"}
            )
            print(f"   状态码: {add_msg_response.status_code}")
            print(f"   响应: {add_msg_response.json()}")
        except Exception as e:
            print(f"   错误: {e}")
        
        print("\n4. 测试获取消息列表接口")
        try:
            msg_list_response = await client.get(
                "/conversation/message/list?conversation_id=test_id",
                headers={"Authorization": "Bearer test_token"}
            )
            print(f"   状态码: {msg_list_response.status_code}")
            print(f"   响应: {msg_list_response.json()}")
        except Exception as e:
            print(f"   错误: {e}")
        
        print("\n=== 测试完成 ===")


if __name__ == "__main__":
    asyncio.run(test_all_conversation_features())
