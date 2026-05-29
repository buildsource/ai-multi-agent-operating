from typing import Any, Optional


class AIOSBaseError(Exception):
    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[dict[str, Any]] = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class AgentError(AIOSBaseError):
    def __init__(self, message: str, agent_id: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Agent {agent_id}: {message}",
            code="AGENT_ERROR",
            status_code=500,
            details={"agent_id": agent_id, **(details or {})},
        )


class WorkflowError(AIOSBaseError):
    def __init__(self, message: str, workflow_id: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Workflow {workflow_id}: {message}",
            code="WORKFLOW_ERROR",
            status_code=500,
            details={"workflow_id": workflow_id, **(details or {})},
        )


class ToolExecutionError(AIOSBaseError):
    def __init__(self, message: str, tool_name: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Tool {tool_name}: {message}",
            code="TOOL_ERROR",
            status_code=500,
            details={"tool_name": tool_name, **(details or {})},
        )


class AuthError(AIOSBaseError):
    def __init__(self, message: str = "Authentication failed", details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=message,
            code="AUTH_ERROR",
            status_code=401,
            details=details,
        )


class NotFoundError(AIOSBaseError):
    def __init__(self, resource: str, resource_id: str):
        super().__init__(
            message=f"{resource} not found: {resource_id}",
            code="NOT_FOUND",
            status_code=404,
            details={"resource": resource, "resource_id": resource_id},
        )


class RateLimitError(AIOSBaseError):
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(
            message=message,
            code="RATE_LIMIT",
            status_code=429,
        )


class ValidationError(AIOSBaseError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=422,
            details=details,
        )
