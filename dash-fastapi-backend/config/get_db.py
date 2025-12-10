from config.database import async_engine, AsyncSessionLocal, Base
# 导入module_admin模块的实体
from module_admin.entity.do.config_do import *
from module_admin.entity.do.dept_do import *
from module_admin.entity.do.dict_do import *
from module_admin.entity.do.job_do import *
from module_admin.entity.do.log_do import *
from module_admin.entity.do.menu_do import *
from module_admin.entity.do.notice_do import *
from module_admin.entity.do.post_do import *
from module_admin.entity.do.role_do import *
from module_admin.entity.do.user_do import *
# 导入module_conversation模块的实体
from module_conversation.entity.do.conversation_do import *
from utils.log_util import logger


async def get_db():
    """
    每一个请求处理完毕后会关闭当前连接，不同的请求使用不同的连接

    :return:
    """
    async with AsyncSessionLocal() as current_db:
        yield current_db


async def init_create_table():
    """
    应用启动时初始化数据库连接

    :return:
    """
    logger.info('初始化数据库连接...')
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info('数据库连接成功')
