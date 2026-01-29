FROM python:3.11-slim

WORKDIR /app

# 让你在容器里能用 ps（之前你遇到 ps: not found）
RUN apt-get update && apt-get install -y --no-install-recommends \
    procps curl \
  && rm -rf /var/lib/apt/lists/*

# 先装 executor_service 依赖（利用缓存）
COPY services/executor_service/pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir -U pip && pip install --no-cache-dir ".[prod]"

# 拷贝 executor_service 代码
COPY services/executor_service/app /app/app

# ✅ 方案B：把 repo 根目录 engine/ 拷进镜像
COPY engine /engine

# 如果 engine 有 pyproject/requirements，就顺手安装（没有也不报错）
RUN if [ -f /engine/pyproject.toml ]; then \
      pip install --no-cache-dir -e /engine; \
    elif [ -f /engine/requirements.txt ]; then \
      pip install --no-cache-dir -r /engine/requirements.txt; \
    fi

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "app.worker"]
