from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional, Union


class ConversationModel(BaseModel):
    """
    会话基础模型
    """
    conversation_id: Optional[int] = Field(None, description='会话ID')
    user_id: Optional[int] = Field(None, description='用户ID')
    title: Optional[str] = Field(None, description='会话标题')
    status: Optional[str] = Field(None, description='会话状态（0正常 1结束）')
    del_flag: Optional[str] = Field(None, description='删除标志（0代表存在 2代表删除）')
    create_by: Optional[str] = Field(None, description='创建者')
    create_time: Optional[datetime] = Field(None, description='创建时间')
    update_by: Optional[str] = Field(None, description='更新者')
    update_time: Optional[datetime] = Field(None, description='更新时间')
    remark: Optional[str] = Field(None, description='备注')

    class Config:
        orm_mode = True


class ConversationPageQueryModel(BaseModel):
    """
    会话分页查询模型
    """
    page_num: int = Field(1, description='当前页码')
    page_size: int = Field(10, description='每页条数')
    user_id: Optional[int] = Field(None, description='用户ID')
    conversation_id: Optional[int] = Field(None, description='会话ID')
    title: Optional[str] = Field(None, description='会话标题')
    status: Optional[str] = Field(None, description='会话状态')
    begin_time: Optional[str] = Field(None, description='开始时间')
    end_time: Optional[str] = Field(None, description='结束时间')


class AddConversationModel(BaseModel):
    """
    新增会话模型
    """
    title: str = Field(..., description='会话标题')
    remark: Optional[str] = Field(None, description='备注')


class EditConversationModel(BaseModel):
    """
    编辑会话模型
    """
    conversation_id: int = Field(..., description='会话ID')
    title: Optional[str] = Field(None, description='会话标题')
    status: Optional[str] = Field(None, description='会话状态')
    remark: Optional[str] = Field(None, description='备注')


class DeleteConversationModel(BaseModel):
    """
    删除会话模型
    """
    conversation_id: List[int] = Field(..., description='会话ID列表')


class MessageModel(BaseModel):
    """
    消息基础模型
    """
    message_id: Optional[int] = Field(None, description='消息ID')
    conversation_id: Optional[int] = Field(None, description='会话ID')
    role: Optional[str] = Field(None, description='角色（user/assistant/system）')
    seq: Optional[int] = Field(None, description='消息顺序')
    del_flag: Optional[str] = Field(None, description='删除标志（0代表存在 2代表删除）')
    create_time: Optional[datetime] = Field(None, description='创建时间')
    contents: Optional[List['MessageContentModel']] = Field([], description='消息内容列表')

    class Config:
        orm_mode = True


class MessagePageQueryModel(BaseModel):
    """
    消息分页查询模型
    """
    page_num: int = Field(1, description='当前页码')
    page_size: int = Field(10, description='每页条数')
    conversation_id: int = Field(..., description='会话ID')
    role: Optional[str] = Field(None, description='角色')
    begin_time: Optional[str] = Field(None, description='开始时间')
    end_time: Optional[str] = Field(None, description='结束时间')


class MessageContentModel(BaseModel):
    """
    消息内容模型
    """
    content_id: Optional[int] = Field(None, description='内容ID')
    message_id: Optional[int] = Field(None, description='消息ID')
    content_type: str = Field(..., description='内容类型（text/image/file）')
    text: Optional[str] = Field(None, description='文本内容')
    image_url: Optional[str] = Field(None, description='图片URL')
    file_url: Optional[str] = Field(None, description='文件URL')
    seq: int = Field(..., description='内容顺序')

    class Config:
        orm_mode = True


class AddMessageModel(BaseModel):
    """
    新增消息模型
    """
    conversation_id: int = Field(..., description='会话ID')
    role: str = Field(..., description='角色（user/assistant/system）')
    contents: List[MessageContentModel] = Field(..., description='消息内容列表')


class EditMessageModel(BaseModel):
    """
    编辑消息模型
    """
    message_id: int = Field(..., description='消息ID')
    role: Optional[str] = Field(None, description='角色（user/assistant/system）')
    contents: Optional[List[MessageContentModel]] = Field(None, description='消息内容列表')


class DeleteMessageModel(BaseModel):
    """
    删除消息模型
    """
    message_id: List[int] = Field(..., description='消息ID列表')


class ConversationDetailModel(ConversationModel):
    """
    会话详情模型
    """
    messages: List[MessageModel] = Field([], description='消息列表')


MessageModel.update_forward_refs()
