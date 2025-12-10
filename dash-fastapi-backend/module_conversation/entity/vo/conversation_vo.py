from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic_validation_decorator import NotBlank, Size, Xss
from typing import List, Literal, Optional, Union
from exceptions.exception import ModelValidatorException


class ConversationModel(BaseModel):
    """
    会话表对应pydantic模型
    """

    model_config = ConfigDict(from_attributes=True)

    conversation_id: Optional[int] = Field(default=None, description='会话ID')
    user_id: Optional[int] = Field(default=None, description='用户ID')
    title: Optional[str] = Field(default=None, description='会话标题')
    status: Optional[Literal['0', '1', '2']] = Field(default=None, description='会话状态（0正常 1归档 2删除）')
    create_by: Optional[str] = Field(default=None, description='创建者')
    create_time: Optional[datetime] = Field(default=None, description='创建时间')
    update_by: Optional[str] = Field(default=None, description='更新者')
    update_time: Optional[datetime] = Field(default=None, description='更新时间')
    remark: Optional[str] = Field(default=None, description='备注')

    @Xss(field_name='title', message='会话标题不能包含脚本字符')
    @NotBlank(field_name='title', message='会话标题不能为空')
    @Size(field_name='title', min_length=1, max_length=255, message='会话标题长度不能超过255个字符')
    def get_title(self):
        return self.title

    def validate_fields(self):
        self.get_title()


class ConversationPageQueryModel(ConversationModel):
    """
    会话分页查询模型
    """

    page_num: Optional[int] = Field(default=1, description='当前页码')
    page_size: Optional[int] = Field(default=10, description='每页条数')
    order_by: Optional[str] = Field(default='create_time', description='排序字段')
    is_desc: Optional[bool] = Field(default=True, description='是否降序')


class MessageContentModel(BaseModel):
    """
    消息内容模型
    """

    model_config = ConfigDict(from_attributes=True)

    content_id: Optional[int] = Field(default=None, description='内容ID')
    message_id: Optional[int] = Field(default=None, description='消息ID')
    content_type: Optional[Literal['text', 'image', 'file']] = Field(default='text', description='内容类型（text/image/file）')
    text: Optional[str] = Field(default=None, description='文本内容')
    image_url: Optional[str] = Field(default=None, description='图片地址')
    seq: Optional[int] = Field(default=1, description='内容序号')

    @model_validator(mode='after')
    def check_content(self) -> 'MessageContentModel':
        if self.content_type == 'text' and not self.text:
            raise ModelValidatorException(message='文本内容不能为空')
        if self.content_type == 'image' and not self.image_url:
            raise ModelValidatorException(message='图片地址不能为空')
        return self


class MessageModel(BaseModel):
    """
    消息表对应pydantic模型
    """

    model_config = ConfigDict(from_attributes=True)

    message_id: Optional[int] = Field(default=None, description='消息ID')
    conversation_id: Optional[int] = Field(default=None, description='会话ID')
    role: Optional[Literal['user', 'assistant', 'system']] = Field(default='user', description='角色（user/assistant/system）')
    seq: Optional[int] = Field(default=1, description='消息序号')
    create_time: Optional[datetime] = Field(default=None, description='创建时间')
    contents: Optional[List[MessageContentModel]] = Field(default=[], description='消息内容列表')


class MessagePageQueryModel(MessageModel):
    """
    消息分页查询模型
    """

    page_num: Optional[int] = Field(default=1, description='当前页码')
    page_size: Optional[int] = Field(default=20, description='每页条数')
    order_by: Optional[str] = Field(default='seq', description='排序字段')
    is_desc: Optional[bool] = Field(default=False, description='是否降序')


class AddConversationModel(ConversationModel):
    """
    新增会话模型
    """

    @model_validator(mode='after')
    def validate_add(self) -> 'AddConversationModel':
        self.validate_fields()
        return self


class EditConversationModel(ConversationModel):
    """
    编辑会话模型
    """

    @model_validator(mode='after')
    def validate_edit(self) -> 'EditConversationModel':
        if not self.conversation_id:
            raise ModelValidatorException(message='会话ID不能为空')
        self.validate_fields()
        return self


class DeleteConversationModel(BaseModel):
    """
    删除会话模型
    """

    conversation_ids: List[int] = Field(description='需要删除的会话ID列表')


class AddMessageModel(MessageModel):
    """
    新增消息模型
    """

    @model_validator(mode='after')
    def validate_add(self) -> 'AddMessageModel':
        if not self.conversation_id:
            raise ModelValidatorException(message='会话ID不能为空')
        if not self.contents:
            raise ModelValidatorException(message='消息内容不能为空')
        for content in self.contents:
            content.check_content()
        return self


class EditMessageModel(MessageModel):
    """
    编辑消息模型
    """

    @model_validator(mode='after')
    def validate_edit(self) -> 'EditMessageModel':
        if not self.message_id:
            raise ModelValidatorException(message='消息ID不能为空')
        if self.contents:
            for content in self.contents:
                content.check_content()
        return self


class DeleteMessageModel(BaseModel):
    """
    删除消息模型
    """

    message_ids: List[int] = Field(description='需要删除的消息ID列表')


class ConversationDetailModel(ConversationModel):
    """
    会话详情模型
    """

    messages: List[MessageModel] = Field(default=[], description='会话消息列表')