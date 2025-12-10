# 会话管理模块接口文档

## 一、接口概述

会话管理模块提供会话和消息的完整CRUD操作，支持按用户ID和会话ID查询会话列表，所有操作均包含权限校验，用户仅能操作自己的会话和消息。

## 二、会话管理接口

### 1. 获取会话列表

**接口地址**: GET `/conversation/list`

**接口权限**: `conversation:list`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|---|---|---|---|
| conversation_id | int | 否 | 会话ID |
| title | string | 否 | 会话标题（模糊查询） |
| page_num | int | 否 | 当前页码，默认1 |
| page_size | int | 否 | 每页条数，默认10 |
| order_by | string | 否 | 排序字段，默认create_time |
| is_desc | bool | 否 | 是否降序，默认true |

**响应示例**:
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "total": 1,
    "rows": [
      {
        "conversation_id": 1,
        "user_id": 1,
        "title": "测试会话",
        "status": "0",
        "create_time": "2024-01-01 12:00:00",
        "update_time": "2024-01-01 12:00:00"
      }
    ]
  }
}
```

### 2. 获取会话详情

**接口地址**: GET `/conversation/{conversation_id}`

**接口权限**: `conversation:query`

**路径参数**:
| 参数名 | 类型 | 必填 | 说明 |
|---|---|---|---|
| conversation_id | int | 是 | 会话ID |

**响应示例**:
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "conversation_id": 1,
    "user_id": 1,
    "title": "测试会话",
    "status": "0",
    "create_time": "2024-01-01 12:00:00",
    "messages": [
      {
        "message_id": 1,
        "role": "user",
        "seq": 1,
        "create_time": "2024-01-01 12:00:00",
        "contents": [
          {
            "content_type": "text",
            "text": "你好",
            "seq": 1
          }
        ]
      }
    ]
  }
}
```

### 3. 新增会话

**接口地址**: POST `/conversation`

**接口权限**: `conversation:add`

**请求体**:
```json
{
  "title": "测试会话",
  "remark": "这是一个测试会话"
}
```

### 4. 编辑会话

**接口地址**: PUT `/conversation`

**接口权限**: `conversation:edit`

**请求体**:
```json
{
  "conversation_id": 1,
  "title": "修改后的会话标题",
  "status": "1"
}
```

### 5. 删除会话

**接口地址**: DELETE `/conversation`

**接口权限**: `conversation:remove`

**请求体**:
```json
{
  "conversation_ids": [1, 2]
}
```

## 三、消息管理接口

### 1. 获取消息列表

**接口地址**: GET `/conversation/message/list`

**接口权限**: `conversation:message:list`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|---|---|---|---|
| message_id | int | 否 | 消息ID |
| conversation_id | int | 否 | 会话ID |
| role | string | 否 | 角色（user/assistant/system） |
| page_num | int | 否 | 当前页码，默认1 |
| page_size | int | 否 | 每页条数，默认20 |
| order_by | string | 否 | 排序字段，默认seq |
| is_desc | bool | 否 | 是否降序，默认false |

### 2. 获取消息详情

**接口地址**: GET `/conversation/message/{message_id}`

**接口权限**: `conversation:message:query`

### 3. 新增消息

**接口地址**: POST `/conversation/message`

**接口权限**: `conversation:message:add`

**请求体**:
```json
{
  "conversation_id": 1,
  "role": "user",
  "contents": [
    {
      "content_type": "text",
      "text": "你好，请问有什么可以帮你的？"
    }
  ]
}
```

### 4. 编辑消息

**接口地址**: PUT `/conversation/message`

**接口权限**: `conversation:message:edit`

**请求体**:
```json
{
  "message_id": 1,
  "contents": [
    {
      "content_type": "text",
      "text": "修改后的消息内容"
    }
  ]
}
```

### 5. 删除消息

**接口地址**: DELETE `/conversation/message`

**接口权限**: `conversation:message:remove`

**请求体**:
```json
{
  "message_ids": [1, 2]
}
```

## 四、异常响应格式

```json
{
  "code": 500,
  "message": "会话不存在或无权限访问"
}
```