FROM python:3.11-slim

WORKDIR /app

# tools (optional but useful)
RUN apt-get update && apt-get install -y --no-install-recommends \
    procps curl \
  && rm -rf /var/lib/apt/lists/*

# ---- executor_service deps ----
# 这里不玩 .[prod]，直接用 requirements/pyproject 都行
# 为了“少留债”，我们用 pyproject.toml + 显式兜底安装 httpx
COPY services/executor_service/pyproject.toml /app/pyproject.toml

RUN pip install --no-cache-dir -U pip \
  && pip install --no-cache-dir "redis>=5.0" "httpx>=0.27" "pydantic>=2.8" "pydantic-settings>=2.4"

# ---- executor_service code ----
COPY services/executor_service/app /app/app

# ---- engine (方案B：把 repo 根目录 engine/ 带进镜像) ----
COPY engine /engine

# 如果 engine 有 pyproject.toml，就把它当包装进来（没有也不会报错）
RUN if [ -f /engine/pyproject.toml ]; then \
      pip install --no-cache-dir -e /engine; \
    fi

ENV PYTHONUNBUFFERED=1

CMD ["python", "-u", "-m", "app.worker"]
