# Docker 使用指南

本项目已配置 Docker 和 PostgreSQL 数据库，以下是详细使用说明。

## 目录结构

```
python_demo/
├── docker-compose.yml          # Docker Compose 配置
├── Dockerfile                  # Docker 镜像构建文件
├── init-db/                    # 数据库初始化脚本
│   └── 01-init.sql            # 初始化 SQL 脚本
├── .env                        # 环境变量配置
├── .env.example               # 环境变量示例
└── src/python_demo/
    └── db_config.py           # 数据库连接配置示例
```

## 快速开始

### 1. 启动服务

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 查看运行状态
docker-compose ps
```

### 2. 验证数据库

```bash
# 连接到 PostgreSQL 容器
docker-compose exec db psql -U postgres -d python_demo

# 或者从本地连接（需要安装 postgresql-client）
psql -h localhost -U postgres -d python_demo
```

### 3. 测试数据库连接

```bash
# 运行数据库连接测试
python src/python_demo/db_config.py
```

### 4. 停止服务

```bash
# 停止所有服务
docker-compose down

# 停止并删除数据卷（谨慎使用！）
docker-compose down -v
```

## 配置说明

### PostgreSQL 配置

- **主机**: localhost (本地) / db (Docker 网络内)
- **端口**: 5432
- **数据库**: python_demo
- **用户名**: postgres
- **密码**: postgres
- **连接 URL**: `postgresql://postgres:postgres@localhost:5432/python_demo`

### 数据持久化

数据存储在 Docker volume `postgres_data` 中，即使容器被删除，数据也会保留。

## 数据库初始化

`init-db/01-init.sql` 脚本会在以下情况执行：

- 首次启动 PostgreSQL 容器
- 删除 volume 后重新启动

### 添加更多初始化脚本

在 `init-db/` 目录下创建 `.sql` 文件，按字母顺序执行：

```bash
init-db/
├── 01-init.sql      # 第一个执行
├── 02-seed.sql      # 第二个执行
└── 03-indexes.sql   # 第三个执行
```

## 常用命令

### 查看数据库日志

```bash
docker-compose logs db
```

### 进入数据库容器

```bash
docker-compose exec db bash
```

### 备份数据库

```bash
docker-compose exec db pg_dump -U postgres python_demo > backup.sql
```

### 恢复数据库

```bash
docker-compose exec -T db psql -U postgres -d python_demo < backup.sql
```

### 重置数据库

```bash
# 停止服务并删除数据卷
docker-compose down -v

# 重新启动（会重新初始化）
docker-compose up -d
```

## 在 Python 中使用

```python
from dotenv import load_dotenv
import psycopg2

load_dotenv()

# 连接数据库
conn = psycopg2.connect(
    "postgresql://postgres:postgres@localhost:5432/python_demo"
)
cursor = conn.cursor()

# 执行查询
cursor.execute("SELECT * FROM users;")
users = cursor.fetchall()

cursor.close()
conn.close()
```

## 故障排查

### 容器无法启动

```bash
# 查看详细错误
docker-compose up

# 重新构建
docker-compose up --build
```

### 数据库连接失败

1. 确保容器正在运行：`docker-compose ps`
2. 检查端口是否被占用：`lsof -i :5432`
3. 查看数据库日志：`docker-compose logs db`

### 初始化脚本未执行

初始化脚本只在首次启动时执行。如需重新执行：

```bash
docker-compose down -v
docker-compose up -d
```

## 安全提示

⚠️ **生产环境请修改默认密码！**

当前配置使用默认密码 `postgres`，仅适用于开发环境。生产环境应：

1. 使用强密码
2. 不要将 `.env` 文件提交到版本控制
3. 限制数据库端口的访问
