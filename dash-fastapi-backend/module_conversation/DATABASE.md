# 会话管理模块数据库操作说明

## 一、数据库设计

### 1. 表结构

本模块包含三张核心数据表：

1.  **conversations（会话表）**：存储会话的基本信息
2.  **messages（消息表）**：存储会话中的消息元数据
3.  **message_contents（消息内容表）**：存储消息的具体内容（支持多类型内容）

### 2. 外键关联

- `conversations.user_id` 关联 `sys_user.user_id`，用户删除时级联删除其所有会话
- `messages.conversation_id` 关联 `conversations.conversation_id`，会话删除时级联删除其所有消息
- `message_contents.message_id` 关联 `messages.message_id`，消息删除时级联删除其所有内容

## 二、事务配置

### 1. 全局事务配置

本项目使用FastAPI配合SQLAlchemy异步会话，默认每个请求对应一个独立事务：

```python
# config/get_db.py
def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

### 2. 业务事务边界

在service层中，对于需要保证原子性的操作，统一在service方法末尾调用`await db.commit()`：

```python
# 新增会话时自动提交事务
await ConversationDao.add_conversation(query_db, conversation)
await query_db.commit()
```

### 3. 异常回滚机制

当业务逻辑抛出异常时，通过全局异常处理器自动回滚事务：

```python
# exceptions/handle.py
@app.exception_handler(Exception)
async def all_exception_handler(request: Request, exc: Exception):
    # 获取数据库会话并回滚
    db = request.state.db
    await db.rollback()
    # 返回错误响应
```

## 三、索引使用建议

### 1. 已创建索引

#### conversations表
- `PRIMARY KEY (conversation_id)`：主键索引，用于快速定位会话
- `INDEX idx_user_id (user_id)`：用户ID索引，优化按用户查询会话列表的性能
- `INDEX idx_create_time (create_time)`：创建时间索引，优化按时间排序查询

#### messages表
- `PRIMARY KEY (message_id)`：主键索引，用于快速定位消息
- `INDEX idx_conversation_id (conversation_id)`：会话ID索引，优化按会话查询消息列表的性能
- `INDEX idx_seq (seq)`：消息序号索引，优化按序号排序查询
- `INDEX idx_create_time (create_time)`：创建时间索引，优化按时间排序查询

#### message_contents表
- `PRIMARY KEY (content_id)`：主键索引，用于快速定位消息内容
- `INDEX idx_message_id (message_id)`：消息ID索引，优化按消息查询内容列表的性能
- `INDEX idx_seq (seq)`：内容序号索引，优化按序号排序查询

### 2. 查询优化建议

1.  **按用户查询会话列表**：使用`idx_user_id`索引，避免全表扫描
    ```sql
    SELECT * FROM conversations WHERE user_id = 1 AND status = '0' ORDER BY create_time DESC;
    ```

2.  **按会话查询消息列表**：使用`idx_conversation_id`和`idx_seq`复合索引优化排序查询
    ```sql
    SELECT * FROM messages WHERE conversation_id = 1 ORDER BY seq ASC;
    ```

3.  **模糊查询会话标题**：使用覆盖索引优化查询性能
    ```sql
    CREATE INDEX idx_title ON conversations(title);
    ```

### 3. 分页查询优化

项目中使用统一的分页工具类`PageUtil`，基于SQLAlchemy实现高效分页：

```python
@classmethod
async def paginate(cls, db: AsyncSession, query, page_num: int, page_size: int):
    # 先查询总条数
    total = await db.select(func.count()).select_from(query.order_by(None)).scalar()
    # 再查询分页数据
    offset = (page_num - 1) * page_size
    data = await db.execute(query.offset(offset).limit(page_size))
    
    return PageResponseModel(
        total=total,
        rows=data.scalars().all(),
        page_num=page_num,
        page_size=page_size
    )
```

## 四、参数化查询

### 1. SQL注入防护

所有数据库操作均使用SQLAlchemy的参数化查询，避免SQL注入风险：

```python
# 安全的参数化查询
query = select(Conversation).where(
    Conversation.user_id == user_id,
    Conversation.status == '0',
    query_object.title is None or Conversation.title.contains(query_object.title),
)
```

### 2. 批量操作优化

对于批量新增操作，使用`add_all`提升性能：

```python
# 批量新增消息内容
db.add_all(contents)
await db.flush()
```

## 五、数据清理策略

### 1. 软删除与硬删除

- 会话表支持软删除（status='2'）和硬删除两种方式
- 删除会话时通过外键级联删除关联的消息和消息内容

### 2. 历史数据归档

建议定期归档3个月前的历史会话数据：

```sql
-- 创建归档表
CREATE TABLE conversations_hist LIKE conversations;
CREATE TABLE messages_hist LIKE messages;
CREATE TABLE message_contents_hist LIKE message_contents;

-- 归档数据
INSERT INTO conversations_hist SELECT * FROM conversations WHERE create_time < DATE_SUB(NOW(), INTERVAL 3 MONTH);
INSERT INTO messages_hist SELECT * FROM messages WHERE conversation_id IN (SELECT conversation_id FROM conversations_hist);
INSERT INTO message_contents_hist SELECT * FROM message_contents WHERE message_id IN (SELECT message_id FROM messages_hist);

-- 删除原表数据
DELETE FROM conversations WHERE create_time < DATE_SUB(NOW(), INTERVAL 3 MONTH);
```

## 六、性能监控

### 1. 慢查询监控

在数据库开启慢查询日志，监控执行时间超过1s的SQL语句：

```ini
# MySQL配置
slow_query_log = ON
slow_query_log_file = /var/log/mysql/slow.log
long_query_time = 1
```

### 2. 连接池配置

项目连接池配置在`config/database.py`中：

```python
async_engine = create_async_engine(
    ASYNC_SQLALCHEMY_DATABASE_URL,
    echo=DataBaseConfig.db_echo,
    max_overflow=DataBaseConfig.db_max_overflow,  # 连接池最大溢出连接数
    pool_size=DataBaseConfig.db_pool_size,        # 连接池大小
    pool_recycle=DataBaseConfig.db_pool_recycle,  # 连接回收时间
    pool_timeout=DataBaseConfig.db_pool_timeout,  # 连接超时时间
)
```