from datetime import datetime
from uuid import uuid4
import json

from sqlalchemy import create_engine, text

DB_URL = "postgresql+psycopg2://test_platform:test_platform@localhost:5432/test_platform"

def main():
    engine = create_engine(DB_URL, pool_pre_ping=True)

    execution_id = uuid4().hex
    now_iso = datetime.utcnow().isoformat()

    sql = text("""
        INSERT INTO executions (
            execution_id,
            project_key,
            environment_key,
            test_suite_key,
            status,
            created_at_iso,
            started_at_iso,
            ended_at_iso,
            metrics,
            report_url
        )
        VALUES (
            :execution_id,
            :project_key,
            :environment_key,
            :test_suite_key,
            :status,
            :created_at_iso,
            :started_at_iso,
            :ended_at_iso,
            :metrics,
            :report_url
        )
    """)

    params = {
        "execution_id": execution_id,
        "project_key": "demo_project",
        "environment_key": "local",
        "test_suite_key": "smoke_suite",
        "status": "queued",
        "created_at_iso": now_iso,
        "started_at_iso": None,
        "ended_at_iso": None,
        "metrics": json.dumps({}),   # ✅ json 字符串，100% 稳
        "report_url": None,
    }

    with engine.begin() as conn:
        conn.execute(sql, params)

    print("✅ inserted execution")
    print("execution_id =", execution_id)

if __name__ == "__main__":
    main()
