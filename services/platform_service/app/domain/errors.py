"""Platform error hierarchy.

Why:
- 统一错误类型：让 API/UI/日志更容易定位问题
- 封装底层异常时必须补充上下文（execution_id/env/path/command）
"""


class TestPlatformError(Exception):
    """Base exception for all platform errors."""


class ConfigValidationError(TestPlatformError):
    """Invalid configuration detected."""


class ExecutionTimeoutError(TestPlatformError):
    """Execution exceeded configured time limit."""


class ArtifactNotFoundError(TestPlatformError):
    """Expected artifact file/dir missing."""


class ExecutorUnavailableError(TestPlatformError):
    """Executor cannot be reached or is down."""


class ExternalToolError(TestPlatformError):
    """External tool (pytest/allure/etc.) failed."""
