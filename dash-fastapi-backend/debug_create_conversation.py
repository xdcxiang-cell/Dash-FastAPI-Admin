import asyncio
import httpx

async def main():
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        conversation_data = {
            "conversation_title": "测试会话",
            "conversation_type": "chat",
            "user_id": 1
        }
        
        response = await client.post(
            "/conversation",
            json=conversation_data,
            headers={"Authorization": "Bearer test-skip-login-token"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")

if __name__ == "__main__":
    asyncio.run(main())