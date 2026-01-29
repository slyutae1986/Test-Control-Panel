from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.settings import Settings

from app.interfaces.http.routes.executions import router as executions_router
from app.interfaces.http.routes.executor_hooks import router as executor_hooks_router
from app.interfaces.http.routes.dashboard import router as dashboard_router
from app.interfaces.http.routes.system import router as system_router
from app.interfaces.http.routes.artifacts import router as artifacts_router


def create_app() -> FastAPI:
    s = Settings()
    app = FastAPI(title="Test Platform API")

    if str(getattr(s, "allow_cors", "false")).lower() == "true":
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @app.get("/health")
    def health():
        return {"status": "ok"}

    # Routers must be included AFTER app is created
    app.include_router(executions_router, prefix="/api")
    app.include_router(executor_hooks_router, prefix="/api")
    app.include_router(dashboard_router, prefix="/api")
    app.include_router(system_router, prefix="/api")
    app.include_router(artifacts_router, prefix="/api")

    return app


app = create_app()