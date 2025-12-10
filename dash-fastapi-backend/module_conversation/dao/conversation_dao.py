from datetime import datetime, timezone
from sqlalchemy import and_, delete, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from module_conversation.entity.do.conversation_do import Conversation, Message, MessageContent
from module_conversation.entity.vo.conversation_vo import (
    AddConversationModel,
    AddMessageModel,
    ConversationModel,
    ConversationPageQueryModel,
    EditConversationModel,
    EditMessageModel,
    MessagePageQueryModel,
)
from utils.page_util import PageUtil


class ConversationDao:
    """
    会话管理模块数据库操作层
    """

    @classmethod
    async def get_conversation_list(cls, db: AsyncSession, query_param: ConversationPageQueryModel, user_id: int, is_page: bool = False):
        """
        根据查询参数获取会话列表

        :param db: orm对象
        :param query_param: 查询参数
        :param user_id: 用户ID
        :param is_page: 是否分页
        :return: 会话列表对象
        """
        query = select(Conversation).where(
            Conversation.del_flag == '0',
            Conversation.user_id == user_id
        )

        # 按会话ID查询
        if query_param.conversation_id:
            query = query.where(Conversation.conversation_id == query_param.conversation_id)

        # 按标题模糊查询
        if query_param.title:
            query = query.where(Conversation.title.like(f'%{query_param.title}%'))

        # 按状态查询
        if query_param.status:
            query = query.where(Conversation.status == query_param.status)

        # 按时间范围查询
        if query_param.begin_time:
            query = query.where(Conversation.create_time >= datetime.strptime(query_param.begin_time, '%Y-%m-%d %H:%M:%S'))
        if query_param.end_time:
            query = query.where(Conversation.create_time <= datetime.strptime(query_param.end_time, '%Y-%m-%d %H:%M:%S'))

        query = query.order_by(desc(Conversation.create_time))

        if is_page:
            # 分页查询
            total = await db.scalar(select(func.count(1)).from_statement(query.with_only_columns(Conversation.conversation_id)))
            page_query = PageUtil.handle_page_query(query, query_param.page_num, query_param.page_size)
            conversation_list = (await db.execute(page_query)).scalars().all()
            return total, conversation_list
        else:
            conversation_list = (await db.execute(query)).scalars().all()
            return conversation_list

    @classmethod
    async def get_conversation_detail(cls, db: AsyncSession, conversation_id: int, user_id: int):
        """
        根据会话ID获取会话详情（包含消息列表）

        :param db: orm对象
        :param conversation_id: 会话ID
        :param user_id: 用户ID
        :return: 会话详情对象
        """
        conversation = (await db.execute(
            select(Conversation)
            .options(joinedload(Conversation.messages).joinedload(Message.contents))
            .where(
                Conversation.conversation_id == conversation_id,
                Conversation.user_id == user_id,
                Conversation.del_flag == '0'
            )
        )).scalars().first()

        return conversation

    @classmethod
    async def add_conversation(cls, db: AsyncSession, conversation: AddConversationModel, user_id: int, user_name: str):
        """
        新增会话

        :param db: orm对象
        :param conversation: 新增会话对象
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 新增结果
        """
        db_conversation = Conversation(
            user_id=user_id,
            title=conversation.title,
            remark=conversation.remark,
            create_by=user_name,
            create_time=datetime.now(timezone.utc),
            update_by=user_name,
            update_time=datetime.now(timezone.utc)
        )
        db.add(db_conversation)
        await db.flush()

        return db_conversation

    @classmethod
    async def edit_conversation(cls, db: AsyncSession, conversation: EditConversationModel, user_name: str):
        """
        编辑会话

        :param db: orm对象
        :param conversation: 编辑会话对象
        :param user_name: 用户名
        :return: 编辑结果
        """
        update_data = {
            'update_by': user_name,
            'update_time': datetime.now(timezone.utc)
        }
        if conversation.title:
            update_data['title'] = conversation.title
        if conversation.status:
            update_data['status'] = conversation.status
        if conversation.remark:
            update_data['remark'] = conversation.remark

        await db.execute(
            update(Conversation)
            .where(Conversation.conversation_id == conversation.conversation_id)
            .values(**update_data)
        )

    @classmethod
    async def delete_conversation(cls, db: AsyncSession, conversation_ids: list[int], user_name: str):
        """
        删除会话

        :param db: orm对象
        :param conversation_ids: 会话ID列表
        :param user_name: 用户名
        :return: 删除结果
        """
        await db.execute(
            update(Conversation)
            .where(Conversation.conversation_id.in_(conversation_ids))
            .values(
                del_flag='2',
                update_by=user_name,
                update_time=datetime.now(timezone.utc)
            )
        )


class MessageDao:
    """
    消息管理模块数据库操作层
    """

    @classmethod
    async def get_message_list(cls, db: AsyncSession, query_param: MessagePageQueryModel, user_id: int, is_page: bool = False):
        """
        根据查询参数获取消息列表

        :param db: orm对象
        :param query_param: 查询参数
        :param user_id: 用户ID
        :param is_page: 是否分页
        :return: 消息列表对象
        """
        # 先获取用户的所有会话ID
        user_conversations = (await db.execute(
            select(Conversation.conversation_id)
            .where(Conversation.user_id == user_id, Conversation.del_flag == '0')
        )).scalars().all()

        query = select(Message).where(
            Message.del_flag == '0',
            Message.conversation_id == query_param.conversation_id,
            Message.conversation_id.in_(user_conversations)
        )

        # 按角色查询
        if query_param.role:
            query = query.where(Message.role == query_param.role)

        # 按时间范围查询
        if query_param.begin_time:
            query = query.where(Message.create_time >= datetime.strptime(query_param.begin_time, '%Y-%m-%d %H:%M:%S'))
        if query_param.end_time:
            query = query.where(Message.create_time <= datetime.strptime(query_param.end_time, '%Y-%m-%d %H:%M:%S'))

        query = query.options(joinedload(Message.contents)).order_by(Message.seq)

        if is_page:
            # 分页查询
            total = await db.scalar(select(func.count(1)).from_statement(query.with_only_columns(Message.message_id)))
            page_query = PageUtil.handle_page_query(query, query_param.page_num, query_param.page_size)
            message_list = (await db.execute(page_query)).scalars().all()
            return total, message_list
        else:
            message_list = (await db.execute(query)).scalars().all()
            return message_list

    @classmethod
    async def get_message_detail(cls, db: AsyncSession, message_id: int, user_id: int):
        """
        根据消息ID获取消息详情

        :param db: orm对象
        :param message_id: 消息ID
        :param user_id: 用户ID
        :return: 消息详情对象
        """
        # 先获取用户的所有会话ID
        user_conversations = (await db.execute(
            select(Conversation.conversation_id)
            .where(Conversation.user_id == user_id, Conversation.del_flag == '0')
        )).scalars().all()

        message = (await db.execute(
            select(Message)
            .options(joinedload(Message.contents))
            .where(
                Message.message_id == message_id,
                Message.conversation_id.in_(user_conversations),
                Message.del_flag == '0'
            )
        )).scalars().first()

        return message

    @classmethod
    async def get_max_seq(cls, db: AsyncSession, conversation_id: int):
        """
        获取会话中最大的消息序号

        :param db: orm对象
        :param conversation_id: 会话ID
        :return: 最大序号
        """
        max_seq = await db.scalar(
            select(func.max(Message.seq))
            .where(Message.conversation_id == conversation_id, Message.del_flag == '0')
        )

        return max_seq if max_seq else 0

    @classmethod
    async def add_message(cls, db: AsyncSession, message: AddMessageModel, user_id: int, user_name: str):
        """
        新增消息

        :param db: orm对象
        :param message: 新增消息对象
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 新增结果
        """
        # 获取当前会话最大序号
        max_seq = await cls.get_max_seq(db, message.conversation_id)

        db_message = Message(
            conversation_id=message.conversation_id,
            role=message.role,
            seq=max_seq + 1,
            create_by=user_name,
            create_time=datetime.now(timezone.utc),
            user_id=user_id
        )
        db.add(db_message)
        await db.flush()

        # 添加消息内容
        for index, content in enumerate(message.contents):
            db_content = MessageContent(
                message_id=db_message.message_id,
                content_type=content.content_type,
                text=content.text,
                image_url=content.image_url,
                file_url=content.file_url,
                seq=index + 1
            )
            db.add(db_content)

        await db.flush()
        return db_message

    @classmethod
    async def edit_message(cls, db: AsyncSession, message: EditMessageModel, user_id: int, user_name: str):
        """
        编辑消息

        :param db: orm对象
        :param message: 编辑消息对象
        :param user_id: 用户ID
        :param user_name: 用户名
        :return: 编辑结果
        """
        update_data = {
            'update_by': user_name,
            'update_time': datetime.now(timezone.utc)
        }
        if message.role:
            update_data['role'] = message.role

        if update_data:
            await db.execute(
                update(Message)
                .where(Message.message_id == message.message_id)
                .values(**update_data)
            )

        # 更新消息内容
        if message.contents:
            # 删除原有内容
            await db.execute(
                delete(MessageContent)
                .where(MessageContent.message_id == message.message_id)
            )
            # 添加新内容
            for index, content in enumerate(message.contents):
                db_content = MessageContent(
                    message_id=message.message_id,
                    content_type=content.content_type,
                    text=content.text,
                    image_url=content.image_url,
                    file_url=content.file_url,
                    seq=index + 1
                )
                db.add(db_content)

    @classmethod
    async def delete_message(cls, db: AsyncSession, message_ids: list[int]):
        """
        删除消息

        :param db: orm对象
        :param message_ids: 消息ID列表
        :return: 删除结果
        """
        await db.execute(
            update(Message)
            .where(Message.message_id.in_(message_ids))
            .values(del_flag='2')
        )
