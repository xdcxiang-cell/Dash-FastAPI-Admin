from datetime import datetime
from sqlalchemy import and_, delete, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from module_conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_conversation.entity.vo.conversation_vo import (
    ConversationPageQueryModel,
    MessagePageQueryModel,
)
from utils.page_util import PageUtil


class ConversationDao:
    """
    会话管理模块数据库操作层
    """

    @classmethod
    async def get_conversation_list(cls, db: AsyncSession, query_object: ConversationPageQueryModel, user_id: int, is_page: bool = False):
        """
        获取会话列表信息

        :param db: orm对象
        :param query_object: 查询参数对象
        :param user_id: 用户ID
        :param is_page: 是否开启分页
        :return: 会话列表信息对象
        """
        query = select(Conversation).where(
            and_(
                Conversation.user_id == user_id,
                Conversation.status == '0',
                query_object.conversation_id is None or Conversation.conversation_id == query_object.conversation_id,
                query_object.title is None or Conversation.title.contains(query_object.title),
            )
        )

        # 排序处理
        if query_object.is_desc:
            query = query.order_by(desc(getattr(Conversation, query_object.order_by)))
        else:
            query = query.order_by(getattr(Conversation, query_object.order_by))

        if is_page:
            query_result = await PageUtil.paginate(db, query, query_object.page_num, query_object.page_size)
        else:
            query_result = (await db.execute(query)).scalars().all()

        return query_result

    @classmethod
    async def get_conversation_detail(cls, db: AsyncSession, conversation_id: int, user_id: int):
        """
        获取会话详情信息

        :param db: orm对象
        :param conversation_id: 会话ID
        :param user_id: 用户ID
        :return: 会话详情信息对象
        """
        query_result = (
            await db.execute(
                select(Conversation)
                .options(joinedload(Conversation.messages).joinedload(Message.contents))
                .where(Conversation.conversation_id == conversation_id, Conversation.user_id == user_id, Conversation.status == '0')
            )
        ).scalars().first()

        return query_result

    @classmethod
    async def add_conversation(cls, db: AsyncSession, conversation: Conversation):
        """
        新增会话信息

        :param db: orm对象
        :param conversation: 会话信息对象
        :return: 新增结果
        """
        db.add(conversation)
        await db.flush()

        return conversation

    @classmethod
    async def edit_conversation(cls, db: AsyncSession, conversation_id: int, conversation: dict, user_id: int):
        """
        编辑会话信息

        :param db: orm对象
        :param conversation_id: 会话ID
        :param conversation: 需要更新的会话信息
        :param user_id: 用户ID
        :return: 更新结果
        """
        query_result = (
            await db.execute(
                update(Conversation)
                .where(Conversation.conversation_id == conversation_id, Conversation.user_id == user_id)
                .values(**conversation)
                .returning(Conversation)
            )
        ).scalars().first()

        return query_result

    @classmethod
    async def delete_conversation(cls, db: AsyncSession, conversation_ids: list[int], user_id: int):
        """
        删除会话信息

        :param db: orm对象
        :param conversation_ids: 需要删除的会话ID列表
        :param user_id: 用户ID
        :return: 删除结果
        """
        query_result = await db.execute(
            delete(Conversation)
            .where(Conversation.conversation_id.in_(conversation_ids), Conversation.user_id == user_id)
            .returning(Conversation.conversation_id)
        )

        return query_result.scalars().all()


class MessageDao:
    """
    消息管理模块数据库操作层
    """

    @classmethod
    async def get_message_list(cls, db: AsyncSession, query_object: MessagePageQueryModel, user_id: int, is_page: bool = False):
        """
        获取消息列表信息

        :param db: orm对象
        :param query_object: 查询参数对象
        :param user_id: 用户ID
        :param is_page: 是否开启分页
        :return: 消息列表信息对象
        """
        query = (
            select(Message)
            .options(joinedload(Message.contents))
            .join(Conversation)
            .where(
                and_(
                    Conversation.user_id == user_id,
                    Conversation.status == '0',
                    query_object.message_id is None or Message.message_id == query_object.message_id,
                    query_object.conversation_id is None or Message.conversation_id == query_object.conversation_id,
                    query_object.role is None or Message.role == query_object.role,
                )
            )
        )

        # 排序处理
        if query_object.is_desc:
            query = query.order_by(desc(getattr(Message, query_object.order_by)))
        else:
            query = query.order_by(getattr(Message, query_object.order_by))

        if is_page:
            query_result = await PageUtil.paginate(db, query, query_object.page_num, query_object.page_size)
        else:
            query_result = (await db.execute(query)).scalars().all()

        return query_result

    @classmethod
    async def get_message_detail(cls, db: AsyncSession, message_id: int, user_id: int):
        """
        获取消息详情信息

        :param db: orm对象
        :param message_id: 消息ID
        :param user_id: 用户ID
        :return: 消息详情信息对象
        """
        query_result = (
            await db.execute(
                select(Message)
                .options(joinedload(Message.contents))
                .join(Conversation)
                .where(Message.message_id == message_id, Conversation.user_id == user_id)
            )
        ).scalars().first()

        return query_result

    @classmethod
    async def get_max_seq(cls, db: AsyncSession, conversation_id: int, user_id: int):
        """
        获取会话中最大消息序号

        :param db: orm对象
        :param conversation_id: 会话ID
        :param user_id: 用户ID
        :return: 最大消息序号
        """
        query_result = (
            await db.execute(
                select(func.max(Message.seq))
                .join(Conversation)
                .where(Message.conversation_id == conversation_id, Conversation.user_id == user_id)
            )
        ).scalar()

        return query_result if query_result else 0

    @classmethod
    async def add_message(cls, db: AsyncSession, message: Message):
        """
        新增消息信息

        :param db: orm对象
        :param message: 消息信息对象
        :return: 新增结果
        """
        db.add(message)
        await db.flush()

        return message

    @classmethod
    async def add_message_content_batch(cls, db: AsyncSession, contents: list[MessageContent]):
        """
        批量新增消息内容

        :param db: orm对象
        :param contents: 消息内容列表
        :return: 新增结果
        """
        db.add_all(contents)
        await db.flush()

        return contents

    @classmethod
    async def edit_message(cls, db: AsyncSession, message_id: int, message: dict, user_id: int):
        """
        编辑消息信息

        :param db: orm对象
        :param message_id: 消息ID
        :param message: 需要更新的消息信息
        :param user_id: 用户ID
        :return: 更新结果
        """
        query_result = (
            await db.execute(
                update(Message)
                .where(Message.message_id == message_id)
                .join(Conversation)
                .where(Conversation.user_id == user_id)
                .values(**message)
                .returning(Message)
            )
        ).scalars().first()

        return query_result

    @classmethod
    async def delete_message_content(cls, db: AsyncSession, message_id: int, user_id: int):
        """
        删除消息内容

        :param db: orm对象
        :param message_id: 消息ID
        :param user_id: 用户ID
        :return: 删除结果
        """
        await db.execute(
            delete(MessageContent)
            .where(MessageContent.message_id == message_id)
            .join(Message)
            .join(Conversation)
            .where(Conversation.user_id == user_id)
        )

    @classmethod
    async def delete_message(cls, db: AsyncSession, message_ids: list[int], user_id: int):
        """
        删除消息信息

        :param db: orm对象
        :param message_ids: 需要删除的消息ID列表
        :param user_id: 用户ID
        :return: 删除结果
        """
        query_result = await db.execute(
            delete(Message)
            .where(Message.message_id.in_(message_ids))
            .join(Conversation)
            .where(Conversation.user_id == user_id)
            .returning(Message.message_id)
        )

        return query_result.scalars().all()