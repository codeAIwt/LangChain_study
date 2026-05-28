FROM python:3.12-slim

# 安装系统依赖和 PostgreSQL 客户端
RUN apt-get update && apt-get install -y \
    libpq5 \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 安装 uv 和项目依赖
COPY pyproject.toml uv.lock ./
RUN pip install uv && uv pip install --system -r <(uv pip freeze)

# 安装 PostgreSQL Python 适配器
RUN pip install psycopg2-binary

COPY . .

CMD ["uvicorn", "src.myproject.main:app", "--host", "0.0.0.0", "--port", "8000"]
