from sqlalchemy.ext.asyncio import AsyncSession
from module_conversation.dao.conversation_dao import ConversationDao, MessageDao
from module_conversation.entity.vo.conversation_vo import (
    AddConversationModel,
    AddMessageModel,
    ConversationDetailModel,
    ConversationPageQueryModel,
    EditConversationModel,
    EditMessageModel,
    MessagePageQueryModel,
)
from utils.page_util import PageResponseModel
from module_admin.entity.vo.common_vo import CrudResponseModel


class ConversationService:
    """
    会话管理模块业务逻辑层
    """

    @classmethod
    async def get_conversation_list_services(
        cls, db: AsyncSession, query_param: ConversationPageQueryModel, user_id: int, is_page: bool = False
    ):
        """
        获取会话列表

        :param db: orm对象
        :param query_param: 查询参数
        :param user_id: 用户ID
        :param is_page: 是否分页
        :return: 会话列表结果
        """
        if is_page:
            total, conversation_list = await ConversationDao.get_conversation_list(db, query_param, user_id, is_page)
            return PageResponseModel(total=total, rows=conversation_list)
        else:
            conversation_list = await ConversationDao.get_conversation_list(db, query_param, user_id, is_page)
            return conversation_list

    @classmethod
    async def get_conversation_detail_services(cls, db: AsyncSession, conversation_id: int, user_id: int):
        """
        获取会话详情

        :param db: orm对象
        :param conversation_id: 会话ID
        :param user_id: 用户ID
        :return: 会话详情结果
        """
        conversation = await ConversationDao.get_conversation_detail(db, conversation_id, user_id)
        if not conversation:
            return CrudResponseModel(is_success=False, message='会话不存在或无权限访问')

        return CrudResponseModel(is_success=True, message='获取会话详情成功', result=conversation)

    @classmethod
    async def add_conversation_services(cls, db: AsyncSession, conversation: AddConversationModel, user_id: int, user_name: str):
        """
        新增会话

        :param db: orm对象
        :param conversation: 新增会话对象
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 新增结果
        """
        try:
            db_conversation = await ConversationDao.add_conversation(db, conversation, user_id, user_name)
            # 在commit之前获取conversation_id
            conversation_id = db_conversation.conversation_id
            await db.commit()
            return CrudResponseModel(is_success=True, message='新增会话成功', result={"conversation_id": conversation_id, **conversation.model_dump()})
        except Exception as e:
            await db.rollback()
            error_msg = str(e) if len(str(e)) > 0 else repr(e)
            return CrudResponseModel(is_success=False, message=f'新增会话失败：{error_msg}')

    @classmethod
    async def edit_conversation_services(cls, db: AsyncSession, conversation: EditConversationModel, user_id: int, user_name: str):
        """
        编辑会话

        :param db: orm对象
        :param conversation: 编辑会话对象
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 编辑结果
        """
        # 校验会话是否存在且属于当前用户
        exist_conversation = await ConversationDao.get_conversation_detail(db, conversation.conversation_id, user_id)
        if not exist_conversation:
            return CrudResponseModel(is_success=False, message='会话不存在或无权限修改')

        try:
            await ConversationDao.edit_conversation(db, conversation, user_name)
            await db.commit()
            return CrudResponseModel(is_success=True, message='编辑会话成功')
        except Exception as e:
            await db.rollback()
            return CrudResponseModel(is_success=False, message=f'编辑会话失败：{str(e)}')

    @classmethod
    async def delete_conversation_services(cls, db: AsyncSession, conversation_ids: list[int], user_id: int, user_name: str):
        """
        删除会话

        :param db: orm对象
        :param conversation_ids: 会话ID列表
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 删除结果
        """
        # 校验所有会话是否都属于当前用户
        for conversation_id in conversation_ids:
            exist_conversation = await ConversationDao.get_conversation_detail(db, conversation_id, user_id)
            if not exist_conversation:
                return CrudResponseModel(is_success=False, message=f'会话ID {conversation_id} 不存在或无权限删除')

        try:
            await ConversationDao.delete_conversation(db, conversation_ids, user_name)
            await db.commit()
            return CrudResponseModel(is_success=True, message='删除会话成功')
        except Exception as e:
            await db.rollback()
            return CrudResponseModel(is_success=False, message=f'删除会话失败：{str(e)}')


class MessageService:
    """
    消息管理模块业务逻辑层
    """

    @classmethod
    async def get_message_list_services(
        cls, db: AsyncSession, query_param: MessagePageQueryModel, user_id: int, is_page: bool = False
    ):
        """
        获取消息列表

        :param db: orm对象
        :param query_param: 查询参数
        :param user_id: 用户ID
        :param is_page: 是否分页
        :return: 消息列表结果
        """
        if is_page:
            total, message_list = await MessageDao.get_message_list(db, query_param, user_id, is_page)
            return PageResponseModel(total=total, rows=message_list)
        else:
            message_list = await MessageDao.get_message_list(db, query_param, user_id, is_page)
            return message_list

    @classmethod
    async def get_message_detail_services(cls, db: AsyncSession, message_id: int, user_id: int):
        """
        获取消息详情

        :param db: orm对象
        :param message_id: 消息ID
        :param user_id: 用户ID
        :return: 消息详情结果
        """
        message = await MessageDao.get_message_detail(db, message_id, user_id)
        if not message:
            return CrudResponseModel(is_success=False, message='消息不存在或无权限访问')

        return CrudResponseModel(is_success=True, message='获取消息详情成功', result=message)

    @classmethod
    async def add_message_services(cls, db: AsyncSession, message: AddMessageModel, user_id: int, user_name: str):
        """
        新增消息

        :param db: orm对象
        :param message: 新增消息对象
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 新增结果
        """
        # 校验会话是否存在且属于当前用户
        exist_conversation = await ConversationDao.get_conversation_detail(db, message.conversation_id, user_id)
        if not exist_conversation:
            return CrudResponseModel(is_success=False, message='会话不存在或无权限发送消息')

        try:
            await MessageDao.add_message(db, message, user_id, user_name)
            await db.commit()
            return CrudResponseModel(is_success=True, message='新增消息成功')
        except Exception as e:
            await db.rollback()
            return CrudResponseModel(is_success=False, message=f'新增消息失败：{str(e)}')

    @classmethod
    async def edit_message_services(cls, db: AsyncSession, message: EditMessageModel, user_id: int, user_name: str):
        """
        编辑消息

        :param db: orm对象
        :param message: 编辑消息对象
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 编辑结果
        """
        # 校验消息是否存在且属于当前用户
        exist_message = await MessageDao.get_message_detail(db, message.message_id, user_id)
        if not exist_message:
            return CrudResponseModel(is_success=False, message='消息不存在或无权限修改')

        try:
            await MessageDao.edit_message(db, message, user_id, user_name)
            await db.commit()
            return CrudResponseModel(is_success=True, message='编辑消息成功')
        except Exception as e:
            await db.rollback()
            return CrudResponseModel(is_success=False, message=f'编辑消息失败：{str(e)}')

    @classmethod
    async def delete_message_services(cls, db: AsyncSession, message_ids: list[int], user_id: int):
        """
        删除消息

        :param db: orm对象
        :param message_ids: 消息ID列表
        :param user_id: 用户ID
        :return: 删除结果
        """
        # 校验所有消息是否都属于当前用户
        for message_id in message_ids:
            exist_message = await MessageDao.get_message_detail(db, message_id, user_id)
            if not exist_message:
                return CrudResponseModel(is_success=False, message=f'消息ID {message_id} 不存在或无权限删除')

        try:
            await MessageDao.delete_message(db, message_ids)
            await db.commit()
            return CrudResponseModel(is_success=True, message='删除消息成功')
        except Exception as e:
            await db.rollback()
            return CrudResponseModel(is_success=False, message=f'删除消息失败：{str(e)}')
