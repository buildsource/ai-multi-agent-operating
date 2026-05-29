from app.tools.registry import ToolRegistry, ToolDefinition


async def register_builtin_tools() -> None:
    tools = [
        ToolDefinition(
            name="web_search",
            description="Search the web for up-to-date information",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "num_results": {"type": "integer", "description": "Number of results", "default": 5},
                },
                "required": ["query"],
            },
            category="web",
            timeout=30,
            is_system=True,
        ),
        ToolDefinition(
            name="read_file",
            description="Read contents of a file",
            input_schema={
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to the file"},
                },
                "required": ["filepath"],
            },
            category="filesystem",
            timeout=10,
            is_system=True,
        ),
        ToolDefinition(
            name="execute_code",
            description="Execute Python code in a sandboxed environment",
            input_schema={
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "Python code to execute"},
                    "timeout": {"type": "integer", "description": "Execution timeout in seconds", "default": 10},
                },
                "required": ["code"],
            },
            category="code",
            timeout=30,
            is_system=True,
        ),
        ToolDefinition(
            name="get_current_time",
            description="Get the current date and time",
            input_schema={
                "type": "object",
                "properties": {
                    "timezone": {"type": "string", "description": "Timezone (e.g., UTC, America/New_York)", "default": "UTC"},
                },
            },
            category="utility",
            timeout=5,
            is_system=True,
        ),
        ToolDefinition(
            name="store_memory",
            description="Store information in the agent's memory system",
            input_schema={
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "Content to remember"},
                    "memory_type": {"type": "string", "description": "Type of memory (episodic, semantic, procedural)", "default": "semantic"},
                    "importance": {"type": "number", "description": "Importance score 0-1", "default": 0.5},
                },
                "required": ["content"],
            },
            category="memory",
            timeout=10,
            is_system=True,
        ),
        ToolDefinition(
            name="retrieve_memory",
            description="Retrieve relevant information from memory",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "limit": {"type": "integer", "description": "Max results", "default": 5},
                },
                "required": ["query"],
            },
            category="memory",
            timeout=10,
            is_system=True,
        ),
        ToolDefinition(
            name="send_webhook",
            description="Send a webhook to an external URL",
            input_schema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Webhook URL"},
                    "payload": {"type": "object", "description": "JSON payload", "default": {}},
                    "method": {"type": "string", "description": "HTTP method", "enum": ["POST", "PUT"], "default": "POST"},
                },
                "required": ["url"],
            },
            category="web",
            timeout=15,
            is_system=True,
        ),
        ToolDefinition(
            name="http_request",
            description="Make an HTTP request to an external API",
            input_schema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Request URL"},
                    "method": {"type": "string", "description": "HTTP method", "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"], "default": "GET"},
                    "headers": {"type": "object", "description": "HTTP headers", "default": {}},
                    "body": {"type": "object", "description": "Request body for POST/PUT/PATCH", "default": {}},
                },
                "required": ["url"],
            },
            category="web",
            timeout=30,
            is_system=True,
        ),
        ToolDefinition(
            name="rag_search",
            description="Search through indexed documents using RAG",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "top_k": {"type": "integer", "description": "Number of results", "default": 5},
                },
                "required": ["query"],
            },
            category="rag",
            timeout=15,
            is_system=True,
        ),
        ToolDefinition(
            name="create_workflow",
            description="Create a new workflow definition",
            input_schema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Workflow name"},
                    "description": {"type": "string", "description": "Workflow description"},
                    "definition": {"type": "object", "description": "Workflow definition with nodes and edges"},
                },
                "required": ["name"],
            },
            category="workflow",
            timeout=10,
            is_system=True,
        ),
    ]

    for tool_def in tools:
        ToolRegistry.register(tool_def)
