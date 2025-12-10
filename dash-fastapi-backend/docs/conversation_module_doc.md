# 会话管理模块文档

## 一、模块概述
会话管理模块提供完整的会话和消息CRUD功能，支持按用户ID查询会话列表，实现用户权限隔离，确保用户仅能操作自己的会话和消息。

## 二、数据库设计

### 1. 表结构

#### 会话表（conversations）
| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| conversation_id | int | 会话ID（主键） | 自增 |
| user_id | int | 用户ID（外键） | 关联sys_user.user_id，级联删除 |
| title | varchar(255) | 会话标题 | 必填 |
| status | char(1) | 会话状态（0正常 1结束） | 默认为0 |
| del_flag | char(1) | 删除标志（0存在 2删除） | 默认为0 |
| create_by | varchar(64) | 创建者 | 默认为空 |
| create_time | datetime | 创建时间 | 默认当前时间 |
| update_by | varchar(64) | 更新者 | 默认为空 |
| update_time | datetime | 更新时间 | 默认当前时间，自动更新 |
| remark | varchar(500) | 备注 | 可为空 |

#### 消息表（messages）
| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| message_id | int | 消息ID（主键） | 自增 |
| conversation_id | int | 会话ID（外键） | 关联conversations.conversation_id，级联删除 |
| role | varchar(20) | 角色（user/assistant/system） | 必填 |
| seq | int | 消息顺序 | 必填 |
| del_flag | char(1) | 删除标志（0存在 2删除） | 默认为0 |
| create_time | datetime | 创建时间 | 默认当前时间 |

#### 消息内容表（message_contents）
| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| content_id | int | 内容ID（主键） | 自增 |
| message_id | int | 消息ID（外键） | 关联messages.message_id，级联删除 |
| content_type | varchar(20) | 内容类型（text/image/file） | 必填 |
| text | longtext | 文本内容 | 可为空 |
| image_url | varchar(500) | 图片URL | 可为空 |
| file_url | varchar(500) | 文件URL | 可为空 |
| seq | int | 内容顺序 | 必填 |
| create_time | datetime | 创建时间 | 默认当前时间 |

### 2. 索引优化
- `conversations`表：`idx_user_id(user_id)`、`idx_create_time(create_time)`
- `messages`表：`idx_conversation_id(conversation_id)`、`idx_seq(seq)`
- `message_contents`表：`idx_message_id(message_id)`、`idx_seq(seq)`

### 3. 事务配置
- 所有新增、更新、删除操作均使用数据库事务
- 会话和消息操作保持原子性，要么全部成功，要么全部回滚
- 级联删除配置：删除会话自动删除关联消息，删除消息自动删除关联内容

## 三、接口文档

### 通用说明
- 所有接口均需要在请求头中携带`Authorization: Bearer {token}`令牌
- 接口统一返回格式：
```json
{
  "code": 200,
  "msg": "成功",
  "data": {}
}
```

### 1. 会话管理接口

#### 1.1 创建会话
**接口地址**：POST /conversation
**请求参数**：
```json
{
  "user_id": 1,
  "title": "测试会话",
  "status": "0",
  "remark": "这是一个测试会话"
}
```
**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": {
    "conversation_id": 1,
    "user_id": 1,
    "title": "测试会话",
    "status": "0",
    "create_time": "2024-05-10 12:00:00"
  }
}
```

#### 1.2 查询会话列表
**接口地址**：GET /conversation/list
**请求参数**（Query）：
- user_id: 用户ID（必填）
- page_num: 页码（默认1）
- page_size: 每页数量（默认10）
- title: 会话标题（可选，模糊查询）
- status: 会话状态（可选）

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": {
    "total": 10,
    "rows": [
      {
        "conversation_id": 1,
        "user_id": 1,
        "title": "测试会话",
        "status": "0",
        "create_time": "2024-05-10 12:00:00"
      }
    ]
  }
}
```

#### 1.3 查询会话详情
**接口地址**：GET /conversation/{conversation_id}
**路径参数**：conversation_id: 会话ID

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": {
    "conversation_id": 1,
    "user_id": 1,
    "title": "测试会话",
    "status": "0",
    "remark": "这是一个测试会话",
    "create_time": "2024-05-10 12:00:00",
    "update_time": "2024-05-10 12:00:00"
  }
}
```

#### 1.4 更新会话
**接口地址**：PUT /conversation
**请求参数**：
```json
{
  "conversation_id": 1,
  "title": "更新后的会话标题",
  "status": "1",
  "remark": "更新后的备注"
}
```

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": null
}
```

#### 1.5 删除会话
**接口地址**：DELETE /conversation/{conversation_id}
**路径参数**：conversation_id: 会话ID

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": null
}
```

### 2. 消息管理接口

#### 2.1 创建消息
**接口地址**：POST /conversation/message
**请求参数**：
```json
{
  "conversation_id": 1,
  "role": "user",
  "seq": 1,
  "contents": [
    {
      "content_type": "text",
      "text": "你好",
      "seq": 1
    },
    {
      "content_type": "image",
      "image_url": "https://example.com/image.jpg",
      "seq": 2
    }
  ]
}
```

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": {
    "message_id": 1,
    "conversation_id": 1,
    "role": "user",
    "seq": 1,
    "create_time": "2024-05-10 12:00:00"
  }
}
```

#### 2.2 查询消息列表
**接口地址**：GET /conversation/message/list
**请求参数**（Query）：
- conversation_id: 会话ID（必填）
- page_num: 页码（默认1）
- page_size: 每页数量（默认10）
- role: 角色（可选）

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": {
    "total": 5,
    "rows": [
      {
        "message_id": 1,
        "conversation_id": 1,
        "role": "user",
        "seq": 1,
        "create_time": "2024-05-10 12:00:00",
        "contents": [
          {
            "content_id": 1,
            "content_type": "text",
            "text": "你好"
          }
        ]
      }
    ]
  }
}
```

#### 2.3 查询消息详情
**接口地址**：GET /conversation/message/{message_id}
**路径参数**：message_id: 消息ID

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": {
    "message_id": 1,
    "conversation_id": 1,
    "role": "user",
    "seq": 1,
    "create_time": "2024-05-10 12:00:00",
    "contents": [
      {
        "content_id": 1,
        "content_type": "text",
        "text": "你好"
      }
    ]
  }
}
```

#### 2.4 更新消息
**接口地址**：PUT /conversation/message
**请求参数**：
```json
{
  "message_id": 1,
  "seq": 1,
  "contents": [
    {
      "content_id": 1,
      "content_type": "text",
      "text": "更新后的消息内容",
      "seq": 1
    }
  ]
}
```

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": null
}
```

#### 2.5 删除消息
**接口地址**：DELETE /conversation/message/{message_id}
**路径参数**：message_id: 消息ID

**返回示例**：
```json
{
  "code": 200,
  "msg": "成功",
  "data": null
}
```

## 四、权限校验
1. **用户身份校验**：所有接口均需要携带有效的JWT令牌
2. **数据权限校验**：用户只能查询和操作自己创建的会话和消息
3. **操作权限校验**：基于系统权限码控制接口访问（conversation:list、conversation:add等）

## 五、异常处理
| 异常场景 | 错误码 | 错误信息 |
|----------|--------|----------|
| 令牌无效 | 401 | 未授权访问 |
| 参数校验失败 | 400 | 参数错误 |
| 会话不存在 | 404 | 会话不存在 |
| 消息不存在 | 404 | 消息不存在 |
| 无操作权限 | 403 | 无操作权限 |
| 数据库操作失败 | 500 | 服务器内部错误 |

## 六、性能优化
1. **索引优化**：所有查询均使用索引字段，避免全表扫描
2. **分页查询**：列表查询默认分页，限制单次查询数据量
3. **关联查询优化**：使用JOIN查询替代多次单表查询
4. **批量操作**：支持批量创建消息内容，减少数据库交互次数
5. **缓存策略**：高频访问的会话列表可添加Redis缓存优化性能

## 七、部署说明
1. 执行`sql/conversation.sql`文件初始化数据库表结构
2. 确保模块在系统中注册并配置路由
3. 配置相应的权限菜单和权限码
4. 启动后端服务即可使用所有会话管理接口
