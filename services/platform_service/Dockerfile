FROM python:3.11-slim

WORKDIR /app

# tools (optional)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
  && rm -rf /var/lib/apt/lists/*

# ---- deps ----
# 不使用 .[prod]，直接装平台服务运行必需依赖（少踩坑，后面再回到 pyproject 也行）
RUN pip install --no-cache-dir -U pip \
  && pip install --no-cache-dir \
    "fastapi>=0.110" \
    "uvicorn[standard]>=0.27" \
    "pydantic>=2.8" \
    "pydantic-settings>=2.4" \
    "redis>=5.0" \
    "sqlalchemy>=2.0" \
    "psycopg[binary]>=3.1"

# ---- code ----
# ✅ 关键修复：路径要带上 services/platform_service
COPY services/platform_service/app /app/app

ENV PYTHONUNBUFFERED=1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

