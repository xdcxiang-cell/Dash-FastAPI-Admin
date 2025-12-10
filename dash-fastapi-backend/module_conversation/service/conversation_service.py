from datetime import datetime
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Union
from exceptions.exception import ServiceException
from module_conversation.dao.conversation_dao import ConversationDao, MessageDao
from module_conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_conversation.entity.vo.conversation_vo import (
    AddConversationModel,
    AddMessageModel,
    DeleteConversationModel,
    DeleteMessageModel,
    EditConversationModel,
    EditMessageModel,
    ConversationDetailModel,
    ConversationPageQueryModel,
    MessagePageQueryModel,
)
from module_admin.entity.vo.common_vo import CrudResponseModel
from utils.page_util import PageResponseModel


class ConversationService:
    """
    会话管理模块服务层
    """

    @classmethod
    async def get_conversation_list_services(
        cls, query_db: AsyncSession, query_object: ConversationPageQueryModel, user_id: int, is_page: bool = False
    ):
        """
        获取会话列表信息service

        :param query_db: orm对象
        :param query_object: 查询参数对象
        :param user_id: 用户ID
        :param is_page: 是否开启分页
        :return: 会话列表信息对象
        """
        query_result = await ConversationDao.get_conversation_list(query_db, query_object, user_id, is_page)
        conversation_list_result = query_result

        return conversation_list_result

    @classmethod
    async def get_conversation_detail_services(cls, query_db: AsyncSession, conversation_id: int, user_id: int):
        """
        获取会话详情信息service

        :param query_db: orm对象
        :param conversation_id: 会话ID
        :param user_id: 用户ID
        :return: 会话详情信息对象
        """
        conversation_detail = await ConversationDao.get_conversation_detail(query_db, conversation_id, user_id)
        if not conversation_detail:
            raise ServiceException(message='会话不存在或无权限访问')

        return conversation_detail

    @classmethod
    async def add_conversation_services(cls, query_db: AsyncSession, add_conversation: AddConversationModel, current_user_name: str):
        """
        新增会话信息service

        :param query_db: orm对象
        :param add_conversation: 新增会话对象
        :param current_user_name: 当前登录用户
        :return: 新增结果
        """
        conversation = Conversation(
            user_id=add_conversation.user_id,
            title=add_conversation.title,
            status=add_conversation.status or '0',
            create_by=current_user_name,
            create_time=datetime.now(),
            update_by=current_user_name,
            update_time=datetime.now(),
            remark=add_conversation.remark
        )
        await ConversationDao.add_conversation(query_db, conversation)
        await query_db.commit()

        return CrudResponseModel(is_success=True, message='新增会话成功')

    @classmethod
    async def edit_conversation_services(cls, query_db: AsyncSession, edit_conversation: EditConversationModel, current_user_name: str, user_id: int):
        """
        编辑会话信息service

        :param query_db: orm对象
        :param edit_conversation: 编辑会话对象
        :param current_user_name: 当前登录用户
        :param user_id: 用户ID
        :return: 更新结果
        """
        # 校验会话是否存在且属于当前用户
        existing_conversation = await ConversationDao.get_conversation_detail(query_db, edit_conversation.conversation_id, user_id)
        if not existing_conversation:
            raise ServiceException(message='会话不存在或无权限修改')

        conversation_update = {
            'title': edit_conversation.title,
            'status': edit_conversation.status,
            'update_by': current_user_name,
            'update_time': datetime.now(),
            'remark': edit_conversation.remark
        }
        await ConversationDao.edit_conversation(query_db, edit_conversation.conversation_id, conversation_update, user_id)
        await query_db.commit()

        return CrudResponseModel(is_success=True, message='编辑会话成功')

    @classmethod
    async def delete_conversation_services(cls, query_db: AsyncSession, delete_conversation: DeleteConversationModel, user_id: int):
        """
        删除会话信息service

        :param query_db: orm对象
        :param delete_conversation: 删除会话对象
        :param user_id: 用户ID
        :return: 删除结果
        """
        deleted_ids = await ConversationDao.delete_conversation(query_db, delete_conversation.conversation_ids, user_id)
        if not deleted_ids:
            raise ServiceException(message='会话不存在或无权限删除')
        await query_db.commit()

        return CrudResponseModel(is_success=True, message=f'成功删除{len(deleted_ids)}个会话')


class MessageService:
    """
    消息管理模块服务层
    """

    @classmethod
    async def get_message_list_services(
        cls, query_db: AsyncSession, query_object: MessagePageQueryModel, user_id: int, is_page: bool = False
    ):
        """
        获取消息列表信息service

        :param query_db: orm对象
        :param query_object: 查询参数对象
        :param user_id: 用户ID
        :param is_page: 是否开启分页
        :return: 消息列表信息对象
        """
        query_result = await MessageDao.get_message_list(query_db, query_object, user_id, is_page)
        if is_page:
            message_list_result = PageResponseModel(**query_result.model_dump())
        else:
            message_list_result = query_result

        return message_list_result

    @classmethod
    async def get_message_detail_services(cls, query_db: AsyncSession, message_id: int, user_id: int):
        """
        获取消息详情信息service

        :param query_db: orm对象
        :param message_id: 消息ID
        :param user_id: 用户ID
        :return: 消息详情信息对象
        """
        message_detail = await MessageDao.get_message_detail(query_db, message_id, user_id)
        if not message_detail:
            raise ServiceException(message='消息不存在或无权限访问')

        return message_detail

    @classmethod
    async def add_message_services(cls, query_db: AsyncSession, add_message: AddMessageModel, user_id: int):
        """
        新增消息信息service

        :param query_db: orm对象
        :param add_message: 新增消息对象
        :param user_id: 用户ID
        :return: 新增结果
        """
        # 获取最大消息序号
        max_seq = await MessageDao.get_max_seq(query_db, add_message.conversation_id, user_id)
        message_seq = max_seq + 1

        message = Message(
            conversation_id=add_message.conversation_id,
            role=add_message.role,
            seq=message_seq,
            create_time=datetime.now()
        )
        await MessageDao.add_message(query_db, message)

        # 添加消息内容
        contents = []
        for idx, content in enumerate(add_message.contents):
            message_content = MessageContent(
                message_id=message.message_id,
                content_type=content.content_type,
                text=content.text,
                image_url=content.image_url,
                seq=idx + 1
            )
            contents.append(message_content)
        await MessageDao.add_message_content_batch(query_db, contents)
        await query_db.commit()

        return CrudResponseModel(is_success=True, message='新增消息成功')

    @classmethod
    async def edit_message_services(cls, query_db: AsyncSession, edit_message: EditMessageModel, user_id: int):
        """
        编辑消息信息service

        :param query_db: orm对象
        :param edit_message: 编辑消息对象
        :param user_id: 用户ID
        :return: 更新结果
        """
        # 校验消息是否存在且属于当前用户
        existing_message = await MessageDao.get_message_detail(query_db, edit_message.message_id, user_id)
        if not existing_message:
            raise ServiceException(message='消息不存在或无权限修改')

        message_update = {}
        if edit_message.role is not None:
            message_update['role'] = edit_message.role
        if edit_message.seq is not None:
            message_update['seq'] = edit_message.seq

        if message_update:
            await MessageDao.edit_message(query_db, edit_message.message_id, message_update, user_id)

        # 更新消息内容
        if edit_message.contents:
            # 删除原有内容
            await MessageDao.delete_message_content(query_db, edit_message.message_id, user_id)
            # 添加新内容
            contents = []
            for idx, content in enumerate(edit_message.contents):
                message_content = MessageContent(
                    message_id=edit_message.message_id,
                    content_type=content.content_type,
                    text=content.text,
                    image_url=content.image_url,
                    seq=idx + 1
                )
                contents.append(message_content)
            await MessageDao.add_message_content_batch(query_db, contents)

        await query_db.commit()

        return CrudResponseModel(is_success=True, message='编辑消息成功')

    @classmethod
    async def delete_message_services(cls, query_db: AsyncSession, delete_message: DeleteMessageModel, user_id: int):
        """
        删除消息信息service

        :param query_db: orm对象
        :param delete_message: 删除消息对象
        :param user_id: 用户ID
        :return: 删除结果
        """
        deleted_ids = await MessageDao.delete_message(query_db, delete_message.message_ids, user_id)
        if not deleted_ids:
            raise ServiceException(message='消息不存在或无权限删除')
        await query_db.commit()

        return CrudResponseModel(is_success=True, message=f'成功删除{len(deleted_ids)}条消息')