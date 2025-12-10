import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from module_conversation.service.conversation_service import ConversationService
from module_conversation.entity.vo.conversation_vo import AddConversationModel
from config.database import Base

# 使用测试数据库
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./test.db"
async_engine = create_async_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=async_engine, class_=AsyncSession)

async def main():
    # 创建测试表
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 获取数据库会话
    db = TestingSessionLocal()
    
    try:
        # 创建测试会话
        conversation = AddConversationModel(title="测试会话", remark="测试备注")
        print(f"Creating conversation: {conversation}")
        
        # 调用服务层方法
        result = await ConversationService.add_conversation_services(db, conversation, 1, "test_user")
        print(f"Service result: {result}")
        print(f"Result is_success: {result.is_success}")
        print(f"Result message: {result.message}")
        print(f"Result result: {result.result}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await db.close()

if __name__ == "__main__":
    asyncio.run(main())