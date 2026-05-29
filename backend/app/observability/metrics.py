from typing import Any, Optional
from prometheus_client import Counter, Histogram, Gauge, generate_latest, REGISTRY
from app.core.logging import get_logger

logger = get_logger("metrics")


class MetricsCollector:
    def __init__(self):
        self.agent_executions = Counter(
            "agent_executions_total",
            "Total number of agent executions",
            ["agent_id", "status"],
        )
        self.workflow_executions = Counter(
            "workflow_executions_total",
            "Total number of workflow executions",
            ["workflow_id", "status"],
        )
        self.tool_calls = Counter(
            "tool_calls_total",
            "Total number of tool calls",
            ["tool_name", "status"],
        )
        self.token_usage = Counter(
            "token_usage_total",
            "Total token usage",
            ["model", "agent_id"],
        )
        self.execution_duration = Histogram(
            "execution_duration_ms",
            "Execution duration in milliseconds",
            ["operation_type", "agent_id"],
            buckets=[10, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 30000],
        )
        self.active_agents = Gauge(
            "active_agents_total",
            "Number of currently active agents",
        )
        self.queue_depth = Gauge(
            "queue_depth_total",
            "Current queue depth",
            ["queue_name"],
        )
        self.memory_usage = Gauge(
            "memory_entries_total",
            "Total memory entries",
            ["memory_type"],
        )
        self.latency_p50 = Gauge(
            "latency_p50_ms",
            "P50 latency in milliseconds",
            ["operation"],
        )
        self.latency_p95 = Gauge(
            "latency_p95_ms",
            "P95 latency in milliseconds",
            ["operation"],
        )
        self.latency_p99 = Gauge(
            "latency_p99_ms",
            "P99 latency in milliseconds",
            ["operation"],
        )

    def track_agent_execution(self, agent_id: str, status: str) -> None:
        self.agent_executions.labels(agent_id=agent_id, status=status).inc()

    def track_workflow_execution(self, workflow_id: str, status: str) -> None:
        self.workflow_executions.labels(workflow_id=workflow_id, status=status).inc()

    def track_tool_call(self, tool_name: str, status: str) -> None:
        self.tool_calls.labels(tool_name=tool_name, status=status).inc()

    def track_token_usage(self, tokens: int, model: str, agent_id: str) -> None:
        self.token_usage.labels(model=model, agent_id=agent_id).inc(tokens)

    def track_execution_duration(self, duration_ms: float, operation: str, agent_id: str) -> None:
        self.execution_duration.labels(operation_type=operation, agent_id=agent_id).observe(duration_ms)

    def set_active_agents(self, count: int) -> None:
        self.active_agents.set(count)

    def set_queue_depth(self, queue_name: str, depth: int) -> None:
        self.queue_depth.labels(queue_name=queue_name).set(depth)

    def get_metrics(self) -> bytes:
        return generate_latest(REGISTRY)


metrics_collector = MetricsCollector()
