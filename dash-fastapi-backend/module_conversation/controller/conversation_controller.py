from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from pydantic_validation_decorator import ValidateFields
from config.get_db import get_db
from module_admin.annotation.log_annotation import Log
from module_admin.aspect.interface_auth import CheckUserInterfaceAuth
from module_admin.entity.vo.user_vo import CurrentUserModel
from module_admin.service.login_service import LoginService
from config.enums import BusinessType
from module_conversation.entity.vo.conversation_vo import (
    AddConversationModel,
    AddMessageModel,
    ConversationPageQueryModel,
    DeleteConversationModel,
    DeleteMessageModel,
    EditConversationModel,
    EditMessageModel,
    MessagePageQueryModel,
)
from module_conversation.service.conversation_service import ConversationService, MessageService
from utils.log_util import logger
from utils.page_util import PageResponseModel
from utils.response_util import ResponseUtil


conversationController = APIRouter(prefix='/conversation', dependencies=[Depends(LoginService.get_current_user)])


@conversationController.get(
    '/list', response_model=PageResponseModel, dependencies=[Depends(CheckUserInterfaceAuth('conversation:list'))]
)
async def get_conversation_list(
    request: Request,
    conversation_page_query: ConversationPageQueryModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    # 获取分页数据
    conversation_page_query_result = await ConversationService.get_conversation_list_services(
        query_db, conversation_page_query, current_user.user.user_id, is_page=True
    )
    logger.info('获取会话列表成功')

    return ResponseUtil.success(model_content=conversation_page_query_result)


@conversationController.get(
    '/detail/{conversation_id}', dependencies=[Depends(CheckUserInterfaceAuth('conversation:query'))]
)
async def get_conversation_detail(
    request: Request,
    conversation_id: int,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    # 获取会话详情
    conversation_detail_result = await ConversationService.get_conversation_detail_services(
        query_db, conversation_id, current_user.user.user_id
    )
    logger.info('获取会话详情成功')

    return ResponseUtil.success(data=conversation_detail_result.data, msg=conversation_detail_result.message)


@conversationController.post('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:add'))])
@ValidateFields(validate_model='add_conversation')
@Log(title='会话管理', business_type=BusinessType.INSERT)
async def add_conversation(
    request: Request,
    add_conversation: AddConversationModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    add_conversation_result = await ConversationService.add_conversation_services(
        query_db, add_conversation, current_user.user.user_id, current_user.user.user_name
    )
    logger.info(add_conversation_result.message)

    return ResponseUtil.success(data=add_conversation_result.result, msg=add_conversation_result.message)


@conversationController.put('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:edit'))])
@ValidateFields(validate_model='edit_conversation')
@Log(title='会话管理', business_type=BusinessType.UPDATE)
async def edit_conversation(
    request: Request,
    edit_conversation: EditConversationModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    edit_conversation_result = await ConversationService.edit_conversation_services(
        query_db, edit_conversation, current_user.user.user_id, current_user.user.user_name
    )
    logger.info(edit_conversation_result.message)

    return ResponseUtil.success(msg=edit_conversation_result.message)


@conversationController.delete('', dependencies=[Depends(CheckUserInterfaceAuth('conversation:remove'))])
@Log(title='会话管理', business_type=BusinessType.DELETE)
async def delete_conversation(
    request: Request,
    delete_conversation: DeleteConversationModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    delete_conversation_result = await ConversationService.delete_conversation_services(
        query_db, delete_conversation.conversation_id, current_user.user.user_id, current_user.user.user_name
    )
    logger.info(delete_conversation_result.message)

    return ResponseUtil.success(msg=delete_conversation_result.message)


# ------------------------------ 消息管理接口 ------------------------------


@conversationController.get(
    '/message/list', response_model=PageResponseModel, dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:list'))]
)
async def get_message_list(
    request: Request,
    message_page_query: MessagePageQueryModel = Query(),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    # 获取分页数据
    message_page_query_result = await MessageService.get_message_list_services(
        query_db, message_page_query, current_user.user.user_id, is_page=True
    )
    logger.info('获取消息列表成功')

    return ResponseUtil.success(model_content=message_page_query_result)


@conversationController.get(
    '/message/detail/{message_id}', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:query'))]
)
async def get_message_detail(
    request: Request,
    message_id: int,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    # 获取消息详情
    message_detail_result = await MessageService.get_message_detail_services(
        query_db, message_id, current_user.user.user_id
    )
    logger.info('获取消息详情成功')

    return ResponseUtil.success(data=message_detail_result.data, msg=message_detail_result.message)


@conversationController.post('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:add'))])
@ValidateFields(validate_model='add_message')
@Log(title='消息管理', business_type=BusinessType.INSERT)
async def add_message(
    request: Request,
    add_message: AddMessageModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    add_message_result = await MessageService.add_message_services(
        query_db, add_message, current_user.user.user_id, current_user.user.user_name
    )
    logger.info(add_message_result.message)

    return ResponseUtil.success(msg=add_message_result.message)


@conversationController.put('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:edit'))])
@ValidateFields(validate_model='edit_message')
@Log(title='消息管理', business_type=BusinessType.UPDATE)
async def edit_message(
    request: Request,
    edit_message: EditMessageModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    edit_message_result = await MessageService.edit_message_services(
        query_db, edit_message, current_user.user.user_id, current_user.user.user_name
    )
    logger.info(edit_message_result.message)

    return ResponseUtil.success(msg=edit_message_result.message)


@conversationController.delete('/message', dependencies=[Depends(CheckUserInterfaceAuth('conversation:message:remove'))])
@Log(title='消息管理', business_type=BusinessType.DELETE)
async def delete_message(
    request: Request,
    delete_message: DeleteMessageModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
):
    delete_message_result = await MessageService.delete_message_services(
        query_db, delete_message.message_id, current_user.user.user_id
    )
    logger.info(delete_message_result.message)

    return ResponseUtil.success(msg=delete_message_result.message)
