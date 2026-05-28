# LangChain PostgreSQL 持久化配置指南

## 已安装的依赖

```bash
langgraph-checkpoint-postgres==3.1.0
psycopg2-binary==2.9.12
```

## 使用步骤

### 1. 确保 Docker 容器运行中

```bash
# 启动 PostgreSQL 容器
docker-compose up -d

# 查看状态
docker-compose ps
```

### 2. 在 Notebook 中使用

你的 notebook 已经配置好了！按顺序执行以下单元格：

```python
# 1. 导入并配置 Checkpointer
from langgraph.checkpoint.postgres import PostgresSaver
checkpointer = PostgresSaver.from_conn_string(DB_URL)
checkpointer.setup()  # 首次运行需要初始化表

# 2. 创建 agent（带 checkpointer）
agent = create_agent(
    model="deepseek-chat",
    system_prompt=SYSTEM_PROMPT,
    checkpointer=checkpointer,
)

# 3. 使用 config 配置线程 ID
config = {"configurable": {"thread_id": "your-conversation-id"}}

# 4. 对话（会被保存到数据库）
result = agent.invoke(HumanMessage(content="你好"), config=config)
```

## 工作原理

### 自动创建的表

当你第一次运行 `checkpointer.setup()` 时，会自动创建以下表：

```sql
checkpoints           # 存储对话检查点
checkpoints_blobs     # 存储大对象数据
threads               # 存储线程信息
```

### 线程管理

每个 `thread_id` 代表一次独立的对话：

```python
# 对话 A
config_a = {"configurable": {"thread_id": "conversation-A"}}
agent.invoke(HumanMessage(content="你好"), config=config_a)

# 对话 B（完全不同的历史）
config_b = {"configurable": {"thread_id": "conversation-B"}}
agent.invoke(HumanMessage(content="你好"), config=config_b)
```

## 验证数据库

### 查看表

```bash
docker-compose exec db psql -U postgres -d python_demo

# 执行 SQL
\dt  # 列出所有表
```

### 查看对话数据

```sql
-- 查看所有线程
SELECT thread_id, created_at FROM threads;

-- 查看检查点
SELECT thread_id, checkpoint_ns, created_at FROM checkpoints;
```

## 实际使用示例

### 多用户对话

```python
# 用户 1 的对话
user1_config = {"configurable": {"thread_id": "user-001"}}
result1 = agent.invoke(HumanMessage(content="我是 Alice"), config=user1_config)

# 用户 2 的对话
user2_config = {"configurable": {"thread_id": "user-002"}}
result2 = agent.invoke(HumanMessage(content="我是 Bob"), config=user2_config)

# 继续用户 1 的对话（AI 会记得 Alice）
result3 = agent.invoke(HumanMessage(content="还记得我吗？"), config=user1_config)
```

### 清除对话历史

```python
from langchain_core.messages import RemoveMessage, REMOVE_ALL_MESSAGES

# 清除特定线程的历史
config = {"configurable": {"thread_id": "user-001"}}
agent.invoke({
    "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES)]
}, config=config)
```

## 环境变量配置

`.env` 文件中的配置：

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/python_demo
```

在 Docker 容器内使用时，主机名改为 `db`：

```env
DATABASE_URL=postgresql://postgres:postgres@db:5432/python_demo
```

## 常见问题

### Q: 数据库连接失败？
A: 确保 Docker 容器正在运行：
```bash
docker-compose ps
```

### Q: 表没有创建？
A: 手动调用 `checkpointer.setup()`：
```python
checkpointer.setup()
```

### Q: 如何删除所有数据？
A: 删除 Docker volume：
```bash
docker-compose down -v
docker-compose up -d
```

### Q: 如何备份数据？
A: 使用 pg_dump：
```bash
docker-compose exec db pg_dump -U postgres python_demo > backup.sql
```

## 性能优化

### 连接池

对于生产环境，使用连接池：

```python
from psycopg_pool import ConnectionPool

pool = ConnectionPool(
    "postgresql://postgres:postgres@localhost:5432/python_demo",
    max_size=20
)

checkpointer = PostgresSaver(pool)
```

### 异步支持

```python
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

checkpointer = AsyncPostgresSaver.from_conn_string(DB_URL)
await checkpointer.setup()

# 异步调用
result = await agent.ainvoke(HumanMessage(content="你好"), config=config)
```

## 总结

✅ **优点**：
- 对话历史持久化到数据库
- 支持多用户独立对话
- 重启后数据不丢失
- 自动管理表结构

⚠️ **注意**：
- 需要 Docker 容器运行
- 每个对话需要唯一 `thread_id`
- 首次运行需要调用 `setup()`
