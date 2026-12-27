# OKTIMAS AI Agent — API Endpoints

## Base URL
`https://api.oktimas.ai/v1` (for REST) and `wss://api.oktimas.ai/v1/ws` (for real-time streaming)

## 1. Agent Execution

### POST /tasks
Execute a task through the AI agent.

**Request Body:**
```json
{
  "task": "Find me the latest project status and create a summary",
  "workspace_id": "12345678-1234-1234-1234-123456789abc",
  "project_id": "87654321-4321-4321-4321-cba987654321",
  "session_id": "abcd1234-efgh-5678-ijkl-901234567890",
  "context": {
    "user_role": "member",
    "language": "Roman Urdu"
  }
}
```

**Response:**
```json
{
  "task_id": "xyz-task-001",
  "status": "started",
  "message": "Task started successfully",
  "estimated_completion": "PT30S",
  "created_at": "2026-11-05T12:34:56.789Z"
}
```

### GET /tasks/{task_id}
Get task status.

**Response:**
```json
{
  "task_id": "xyz-task-001",
  "status": "completed",
  "steps": [
    {
      "step_id": 1,
      "action": "analyze_requirements",
      "status": "completed",
      "details": "Requirements analyzed"
    },
    {
      "step_id": 2,
      "action": "retrieve_knowledge",
      "status": "completed",
      "details": "Retrieved 5 relevant documents"
    }
  ],
  "result": {
    "summary": "Marketing team projects: ...",
    "status": "success"
  },
  "created_at": "2026-11-05T12:34:56.789Z",
  "completed_at": "2026-11-05T12:45:23.456Z"
}
```

## 2. Tool Operations

### POST /tools/{tool_name}/execute
Execute a specific tool.

**Path Parameters:**
- `tool_name`: The name of the tool (e.g., `web_search`, `file_read`, `file_write`)

**Request Body:**
```json
{
  "inputs": {
    "query": "Search term or file path",
    "max_results": 5
  },
  "context": {
    "workspace_id": "12345678-1234-1234-1234-123456789abc",
    "project_id": "87654321-4321-4321-4321-cba987654321",
    "user_id": "user123",
    "user_role": "member",
    "requires_approval": false
  }
}
```

**Response:**
```json
{
  "tool_name": "web_search",
  "inputs": { ... },
  "outputs": {
    "results": [
      {
        "title": "Result 1",
        "url": "https://example.com/result1",
        "snippet": "Summary of result 1"
      }
    ],
    "status": "success"
  },
  "approval": {
    "status": "approved"
  },
  "metadata": {
    "trace_id": "trace-001",
    "timestamp": "2026-11-05T12:34:56.789Z"
  }
}
```

### GET /tools/{tool_name}
Get tool details and schema.

**Response:**
```json
{
  "tool_name": "web_search",
  "description": "Search the web for information",
  "inputs": {
    "query": {
      "type": "string",
      "required": true
    }
  },
  "outputs": {
    "results": {
      "type": "array",
      "schema": {
        "title": "string",
        "url": "string",
        "snippet": "string"
      }
    }
  },
  "permissions": {
    "required": ["workspace_id"],
    "user_roles": ["member", "admin"]
  },
  "requires_approval": false
}
```

## 3. Memory Operations

### POST /memory/add
Add to long-term memory.

**Request Body:**
```json
{
  "workspace_id": "12345678-1234-1234-1234-123456789abc",
  "key": "team_preference",
  "value": "Marketing team prefers weekly status updates",
  "user_id": "user123",
  "salience": 0.85
}
```

**Response:**
```json
{
  "memory_id": "mem-001",
  "status": "added",
  "timestamp": "2026-11-05T12:34:56.789Z"
}
```

### GET /memory/search/{query}
Search long-term memory.

**Path Parameters:**
- `query`: The search query (URL encoded)

**Query Parameters:**
- `workspace_id`: Optional filter by workspace
- `k`: Number of results (default 5)

**Response:**
```json
{
  "results": [
    {
      "memory_id": "mem-001",
      "key": "team_preference",
      "value": "Marketing team prefers weekly status updates",
      "salience": 0.85,
      "created_at": "2026-11-05T12:34:56.789Z"
    }
  ],
  "status": "success"
}
```

## 4. User Management

### POST /auth/login
Authenticate user and return session.

**Request Body:**
```json
{
  "email": "user@oktimas.ai",
  "password": "securePassword"
}
```

**Response:**
```json
{
  "user_id": "user123",
  "token": "jwt_token_string",
  "refresh_token": "refresh_token_string",
  "expires_in": 3600,
  "role": "member",
  "workspace_id": "12345678-1234-1234-1234-123456789abc"
}
```

### POST /auth/logout
Invalidate session.

**Request Body:**
```json
{
  "user_id": "user123",
  "token": "jwt_token_string"
}
```

**Response:**
```json
{
  "status": "logged_out",
  "message": "Successfully logged out"
}
```

## 5. Audit Log

### GET /audit?start_date={start_date}&end_date={end_date}&user_id={user_id}&tool_name={tool_name}
Retrieve audit logs with optional filters.

**Query Parameters:**
- `start_date`: ISO 8601 format
- `end_date`: ISO 8601 format
- `user_id`: Filter by user
- `tool_name`: Filter by tool name

**Response:**
```json
{
  "logs": [
    {
      "log_id": "audit-001",
      "timestamp": "2026-11-05T12:34:56.789Z",
      "user_id": "user123",
      "tool_name": "web_search",
      "action_type": "read",
      "inputs": { ... },
      "outputs": { ... },
      "approval_status": "approved",
      "status_code": 200
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 50
}
```

## 6. Real-time (WebSocket)

### WS /ws/agent
WebSocket endpoint for real-time streaming of agent responses.

**Message Format (Client → Server):**
```json
{
  "type": "task",
  "task": "Find me the latest project status"
}
```

**Message Format (Server → Client):**
```json
{
  "type": "step",
  "step_id": 1,
  "action": "analyze_requirements",
  "status": "in_progress",
  "timestamp": "2026-11-05T12:34:56.789Z"
}
```

### WebSocket Message Types
- `task`: New task request
- `step`: Status update for a step
- `result`: Final result
- `error`: Error occurred
- `approval`: Requires human approval

## 7. System Health

### GET /health
Check system health.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-11-05T12:34:56.789Z",
  "version": "1.0.0",
  "components": {
    "database": "healthy",
    "vector_store": "healthy",
    "memory": "healthy"
  }
}
```

### GET /version
Get current version.

**Response:**
```json
{
  "version": "1.0.0",
  "build": "2026.11.05.1",
  "components": {
    "orchestrator": "1.0.0",
    "tool_registry": "1.0.0",
    "memory": "1.0.0"
  }
}
```

## Error Responses

### Common Error Responses

**401 Unauthorized**
```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Invalid or missing authentication token",
    "details": "Please provide a valid JWT token"
  }
}
```

**403 Forbidden**
```json
{
  "error": {
    "code": "FORBIDDEN",
    "message": "You don't have permission to access this resource",
    "details": "Required role: admin, your role: member"
  }
}
```

**404 Not Found**
```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Resource not found",
    "details": "Task ID xyz-task-001 does not exist"
  }
}
```

**500 Internal Server Error**
```json
{
  "error": {
    "code": "INTERNAL_ERROR",
    "message": "An internal server error occurred",
    "details": "See logs for details"
  }
}
```

## Request/Response Headers

### Request Headers
- `X-API-Key`: API key (for service-to-service authentication)
- `X-User-ID`: User ID (optional, can be extracted from JWT)
- `X-Language`: User's preferred language (e.g., "Roman Urdu", "English")
- `X-Session-ID`: Unique session ID for tracking

### Response Headers
- `X-Task-ID`: Unique task ID for background tasks
- `X-Estimated-Completion`: Estimated time to complete task
- `X-RateLimit-Limit`: Rate limit per minute
- `X-RateLimit-Remaining`: Remaining requests in current window

## Authentication

### JWT Token
- **Header**: `Authorization: Bearer <token>`
- **Payload**: Contains user_id, role, workspace_id, exp, iat
- **Signature**: HMAC-SHA256 with secret key

### Token Refresh
```bash
curl -X POST https://api.oktimas.ai/v1/auth/refresh \
  -H "Authorization: Bearer <refresh_token>" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123"}'
```

## API Testing

### OpenAPI Specification
The API specification is available at `https://api.oktimas.ai/v1/openapi.json`.

### Example curl Commands

```bash
# Execute a task
curl -X POST https://api.oktimas.ai/v1/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Find me the latest project status",
   ancio": "\"}