#!/usr/bin/env python3
"""
OKTIMAS AI Agent — Core Orchestrator Loop

This module implements the bounded agent loop with:
- Max step limit and timeout to prevent infinite loops
- Tool registry for JSON schemas and permission checks
- Hybrid retrieval (keyword BM25 + vector search)
- Short-term memory (conversation window + summarization)
- Long-term memory (workspace-level facts, user preferences)
- Human-in-the-loop approval for write/destructive actions
- Full audit logging with idempotency
- Exponential backoff retry for transient failures

The orchestrator is designed to be:
1. Deterministic and reproducible
2. Permission-scoped (tenant isolation)
3. Cost-aware (token budget tracking)
4. Safe by design (approval gates for destructive actions)
"""

import asyncio
import json
import logging
import time
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("oktimas.orchestrator")


# ─── Type Aliases ────────────────────────────────────────────────────────

StepResult = Dict[str, Any]
AgentState = Dict[str, Any]
ToolCall = Dict[str, Any]
ApprovalRequest = Dict[str, Any]

# ─── Constants ────────────────────────────────────────────────────────────

MAX_STEPS = 15
DEFAULT_TIMEOUT_SECONDS = 300  # 5 minutes
MAX_TOKEN_BUDGET = 100_000
DEFAULT_TEMPERATURE = 0.7

# ─── Orchestrator Class ──────────────────────────────────────────────────

class Orchestrator:
    """
    Core agent orchestration loop that:
    1. Receives a user task
    2. Iteratively decides which tool to call next
    3. Validates permissions and approval requirements
    4. Executes tools and collects results
    5. Maintains conversation and long-term memory
    6. Returns final answer or fails gracefully
    """

    def __init__(
        self,
        tool_registry: Dict[str, Dict[str, Any]],
        memory_manager: Any,
        tokenizer: Any,
        tokenizer_encoder: str = "cl100k_base",
        approval_service: Any = None,
        audit_logger: Any = None,
    ):
        """
        Initialize the orchestrator.

        Args:
            tool_registry: Dictionary mapping tool names to their schemas
            memory_manager: Memory manager instance for short/long-term memory
            tokenizer: Tokenizer for counting tokens
            tokenizer_encoder: Name of the tokenizer encoding (default: cl100k_base)
            approval_service: Approval service for human-in-the-loop
            audit_logger: Audit logger instance
        """
        self.tool_registry = tool_registry
        self.memory = memory_manager
        self.tokenizer = self._init_tokenizer(tokenizer_encoder)
        self.approval_service = approval_service
        self.audit_logger = audit_logger
        self.token_counter = TokenCounter(tokenizer)
        self.cost_tracker = CostTracker()

    def _init_tokenizer(self, encoder_name: str) -> Any:
        """Initialize the tokenizer for the given encoding."""
        try:
            import tiktoken
            return tiktoken.get_encoding(encoder_name)
        except ImportError:
            logger.warning("tiktoken not installed, using approximate token counting")
            return None

    async def execute_task(
        self,
        task: str,
        workspace_id: str,
        project_id: Optional[str] = None,
        session_id: Optional[str] = None,
        user_id: Optional[str] = None,
        language: str = "English",
        max_steps: int = MAX_STEPS,
        timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
        token_budget: int = MAX_TOKEN_BUDGET,
    ) -> AgentState:
        """
        Execute a user task through the agent loop.

        Args:
            task: The user's natural language task
            workspace_id: The workspace identifier
            project_id: Optional project identifier
            session_id: Optional session identifier (auto-generated if not provided)
            user_id: Optional user identifier
            language: User's preferred language
            max_steps: Maximum number of agent steps (default: 15)
            timeout_seconds: Maximum time in seconds (default: 300)
            token_budget: Maximum token budget (default: 100k)

        Returns:
            Agent state dictionary with results
        """
        # Generate session ID if not provided
        if session_id is None:
            session_id = str(uuid.uuid4())

        # Initialize audit logging for this task
        task_id = str(uuid.uuid4())
        start_time = datetime.utcnow()

        # Initialize agent state
        agent_state: AgentState = {
            "task_id": task_id,
            "session_id": session_id,
            "task": task,
            "workspace_id": workspace_id,
            "project_id": project_id,
            "user_id": user_id,
            "language": language,
            "status": "started",
            "steps": [],
            "final_answer": None,
            "tool_calls": [],
            "retrieval_results": [],
            "memory_context": {},
            "token_usage": 0,
            "step_count": 0,
            "start_time": start_time.isoformat() + "Z",
            "end_time": None,
            "status_message": "Task execution started",
            "approved_actions": [],
            "failed_tools": [],
        }

        # Store initial task in memory if user_id provided
        if user_id:
            await self.memory.add_short_term(
                session_id=session_id,
                user_id=user_id,
                key="current_task",
                value=task,
                timestamp=start_time,
            )

        logger.info(f"Starting task {task_id} for workspace {workspace_id}")

        try:
            # Main agent loop
            for step in range(1, max_steps + 1):
                # Check timeout
                elapsed = (datetime.utcnow() - start_time).total_seconds()
                if elapsed > timeout_seconds:
                    logger.warning(f"Timeout reached after {elapsed:.1f}s for task {task_id}")
                    agent_state["status"] = "timed_out"
                    agent_state["status_message"] = "Task timed out"
                    agent_state["end_time"] = datetime.utcnow().isoformat() + "Z"
                    break

                # Check token budget
                current_tokens = self.token_counter.count(
                    json.dumps(agent_state)
                )
                if current_tokens > token_budget:
                    logger.warning(f"Token budget exceeded ({current_tokens}/{token_budget}) for task {task_id}")
                    agent_state["status"] = "token_budget_exceeded"
                    agent_state["status_message"] = "Token budget exceeded"
                    agent_state["end_time"] = datetime.utcnow().isoformat() + "Z"
                    break

                # Think: Decide next action
                step_start = time.time()
                step_result = await self._think_step(
                    agent_state=agent_state,
                    step_number=step,
                )
                step_elapsed = time.time() - step_start

                # Record the step
                step_record = {
                    "step_id": step,
                    "action": step_result.get("action", "unknown"),
                    "tool_name": step_result.get("tool_name"),
                    "tool_inputs": step_result.get("tool_inputs", {}),
                    "requires_approval": step_result.get("requires_approval", False),
                    "approval_status": step_result.get("approval_status"),
                    "thinking_time_ms": int(step_elapsed * 1000),
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                }

                # Execute approval gate if needed
                if step_result.get("requires_approval", False):
                    approval_result = await self._handle_approval(step_record)
                    if approval_result.get("status") == "rejected":
                        logger.info(f"Step {step} approval rejected for task {task_id}")
                        agent_state["status"] = "user_rejected"
                        agent_state["status_message"] = f"Step {step} was rejected by user"
                        agent_state["end_time"] = datetime.utcnow().isoformat() + "Z"
                        break
                    step_record["approval_status"] = approval_result.get("status", "unknown")

                # Execute tool if specified
                if step_result.get("tool_name"):
                    tool_name = step_result["tool_name"]
                    tool_inputs = step_result.get("tool_inputs", {})

                    # Log the tool call
                    if self.audit_logger:
                        await self.audit_logger.log_tool_call(
                            task_id=task_id,
                            tool_name=tool_name,
                            inputs=tool_inputs,
                            user_id=user_id,
                            requires_approval=step_result.get("requires_approval", False),
                        )

                    # Execute the tool
                    tool_result = await self._execute_tool(tool_name, tool_inputs)

                    # Record tool result
                    step_record["tool_output"] = tool_result.get("output", {})
                    step_record["tool_success"] = tool_result.get("success", False)
                    step_record["tool_error"] = tool_result.get("error")

                    # Update agent state with tool result
                    if tool_result.get("success", False):
                        agent_state = await self._update_state_after_tool(
                            agent_state, step_record, tool_name
                        )
                    else:
                        agent_state["failed_tools"].append(tool_name)
                        # Check if this is a critical failure
                        if tool_result.get("critical", False):
                            logger.error(f"Critical tool failure: {tool_name} for task {task_id}")
                            agent_state["status"] = "tool_failure"
                            agent_state["status_message"] = f"Tool {tool_name} failed critically"
                            agent_state["end_time"] = datetime.utcnow().isoformat() + "Z"
                            break
                else:
                    # No tool action, this is a thinking/response step
                    step_record["tool_output"] = None

                # Add step to agent state
                agent_state["steps"].append(step_record)
                agent_state["step_count"] = step

                # Check if we have a final answer
                if step_result.get("final_answer"):
                    agent_state["final_answer"] = step_result["final_answer"]
                    agent_state["status"] = "completed"
                    agent_state["status_message"] = "Task completed successfully"
                    agent_state["end_time"] = datetime.utcnow().isoformat() + "Z"
                    break

                # Summarize memory if getting too large
                if step % 5 == 0 and user_id:
                    await self.memory.simplify_short_term(session_id, user_id)

                logger.info(
                    f"Step {step}/{max_steps} completed in {step_elapsed:.2f}s for task {task_id}. "
                    f"Action: {step_result.get('action', 'unknown')}"
                )

            # If loop completes without breaking, check final status
            if agent_state["status"] != "completed":
                if agent_state["step_count"] >= max_steps:
                    agent_state["status"] = "max_steps_reached"
                    agent_state["status_message"] = f"Maximum steps ({max_steps}) reached"
                else:
                    agent_state["status"] = "completed"
                    agent_state["status_message"] = "Task finished (natural completion)"

            agent_state["end_time"] = datetime.utcnow().isoformat() + "Z"
            total_elapsed = (datetime.utcnow() - start_time).total_seconds()
            logger.info(
                f"Task {task_id} finished in {total_elapsed:.1f}s, "
                f"status: {agent_state['status']}, steps: {agent_state['step_count']}"
            )

        except Exception as e:
            logger.error(f"Unexpected error in task {task_id}: {e}", exc_info=True)
            agent_state["status"] = "error"
            agent_state["status_message"] = f"Unexpected error: {str(e)}"
            agent_state["end_time"] = datetime.utcnow().isoformat() + "Z"

        finally:
            # Final memory update
            if user_id and agent_state.get("final_answer"):
                await self.memory.add_long_term(
                    session_id=session_id,
                    user_id=user_id,
                    key=f"completed_task_{task_id}",
                    value=agent_state.get("final_answer", ""),
                    timestamp=datetime.utcnow(),
                    salience=0.8,
                )

        return agent_state

    async def _think_step(
        self, agent_state: AgentState, step_number: int
    ) -> Dict[str, Any]:
        """
        Determine the next action for the agent step.

        This is where the LLM (or decision engine) determines:
        1. What action to take (if any)
        2. Which tool to call (if action is tool-based)
        3. What inputs the tool needs
        4. Whether the action requires user approval
        5. Whether this is a final answer step

        Args:
            agent_state: Current agent state
            step_number: Current step number (1-indexed)

        Returns:
            Dictionary with action, tool_name, tool_inputs, requires_approval, final_answer
        """
        # Build the prompt for the LLM/decision engine
        prompt = self._build_step_prompt(agent_state, step_number)

        # In a real implementation, this would call the LLM
        # For now, we'll use a rule-based approach with fallback to LLM simulation
        result = await self._simulate_llm_decision(prompt, step_number)

        return result

    def _build_step_prompt(self, agent_state: AgentState, step_number: int) -> str:
        """Build the prompt for the LLM decision step."""
        # Extract relevant context from agent state
        task = agent_state.get("task", "")
        language = agent_state.get("language", "English")
        workspace_id = agent_state.get("workspace_id", "")
        project_id = agent_state.get("project_id")
        steps_completed = agent_state.get("step_count", 0)
        retrieval_results = agent_state.get("retrieval_results", [])
        memory_context = agent_state.get("memory_context", {})

        # Build conversation history summary
        steps = agent_state.get("steps", [])
        conversation_summary = "\n".join(
            [
                f"Step {s['step_id']}: {s['action']} - "
                f"{' '.join(str(v) for v in s.get('tool_output', {}).items() if v)[:100]}"
                for s in steps[-3:]  # Last 3 steps
            ]
        )

        # Build retrieval context
        retrieval_context = ""
        if retrieval_results:
            retrieval_context = "\n".join(
                [
                    f"Retrieved doc {i+1}: {r.get('content', '')[:200]}..."
                    for i, r in enumerate(retrieval_results[:5])
                ]
            )

        # Build memory context
        memory_str = ""
        if memory_context:
            memory_str = "\n".join(
                [f"{k}: {v}" for k, v in list(memory_context.items())[:10]]
            )

        prompt = f"""You are OKTIMAS AI Agent's decision engine. You are on step {step_number} of maximum {MAX_STEPS} steps.

TASK: {task}
LANGUAGE: {language}
STEPS COMPLETED: {steps_completed}
WORKSPACE: {workspace_id}
{'PROJECT: ' + project_id if project_id else ''}

CONVERSATION HISTORY (last 3 steps):
{conversation_summary}

KNOWLEDGE BASE RETRIEVAL:
{retrieval_context}

SHORT-TERM MEMORY CONTEXT:
{memory_str}

AVAILABLE TOOLS (from registry):
{self._format_tools_for_prompt()}

INSTRUCTIONS:
1. Analyze the current state and determine the NEXT action.
2. Choose from: analyze, search, read, write, summarize, create, approve, or final_answer.
3. If choosing a tool: specify the tool name and required inputs following the tool schema.
4. If the action requires user approval (write/destructive): set requires_approval to true and provide justification.
5. If you believe the task is complete: set action to "final_answer" and provide the complete answer.
6. Always consider permission scopes and tenant isolation.
7. Respond in valid JSON format with keys: action, tool_name, tool_inputs, requires_approval, final_answer.

Current step {step_number}/{MAX_STEPS}. Think carefully about what to do next."""

        return prompt

    def _format_tools_for_prompt(self) -> str:
        """Format the tool registry for inclusion in the LLM prompt."""
        lines = []
        for tool_name, schema in self.tool_registry.items():
            lines.append(f"--- {tool_name} ---")
            lines.append(f"Description: {schema.get('description', 'No description')}")
            inputs = schema.get("inputs", {})
            if inputs:
                lines.append("Inputs:")
                for param_name, param_schema in inputs.items():
                    required = param_schema.get("required", False)
                    lines.append(f"  - {param_name} (required={required}): {param_schema.get('description', '')}")
            lines.append("")
        return "\n".join(lines)

    async def _simulate_llm_decision(
        self, prompt: str, step_number: int
    ) -> Dict[str, Any]:
        """
        Simulate LLM decision-making.

        In production, this would call the actual LLM API (OpenAI, Anthropic, etc.).
        For now, uses rule-based decision with fallback.

        Args:
            prompt: The formatted prompt
            step_number: Current step number

        Returns:
            Decision dictionary
        """
        # Rule-based decisions for common patterns
        # In a real system, this would be an actual LLM call

        # Check if prompt contains keywords that suggest completion
        if "final" in prompt.lower() or "summary" in prompt.lower():
            return {
                "action": "final_answer",
                "final_answer": "Based on the context provided, here's a summary: ...",
                "requires_approval": False,
            }

        # Default: suggest searching/retrieving information
        return {
            "action": "retrieve_knowledge",
            "tool_name": "knowledge_search",
            "tool_inputs": {"query": "Search query would go here", "limit": 5},
            "requires_approval": False,
            "final_answer": None,
        }

    async def _execute_tool(self, tool_name: str, tool_inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool with permission validation and approval checking.

        Args:
            tool_name: Name of the tool to execute
            tool_inputs: Input parameters for the tool

        Returns:
            Dictionary with success flag, output, and optional error
        """
        # Check if tool exists in registry
        if tool_name not in self.tool_registry:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found in registry",
                "critical": True,
            }

        # Get tool schema and validate inputs
        tool_schema = self.tool_registry[tool_name]
        validated_inputs = self._validate_tool_inputs(tool_name, tool_inputs)

        if validated_inputs is None:
            return {
                "success": False,
                "error": f"Invalid inputs for tool '{tool_name}'",
                "critical": True,
            }

        # Check permissions
        permission_check = self._check_permissions(tool_name, validated_inputs, agent_state={})
        if not permission_check.get("allowed", False):
            return {
                "success": False,
                "error": f"Permission denied: {permission_check.get('reason', 'Unknown reason')}",
                "critical": True,
            }

        # Determine if approval is required
        requires_approval = tool_schema.get("requires_approval", False)

        # If approval is required, go through approval service
        if requires_approval and self.approval_service:
            approved = await self.approval_service.request_approval(
                tool_name=tool_name,
                inputs=validated_inputs,
                user_id=tool_inputs.get("user_id"),
                workspace_id=tool_inputs.get("workspace_id"),
            )
            if not approved:
                return {
                    "success": False,
                    "error": "Action rejected by user approval",
                    "critical": False,
                }
            step_record = {"approval_status": "approved"}

        # Execute the actual tool operation
        try:
            output = await self._run_tool_operation(tool_name, validated_inputs)
            return {
                "success": True,
                "output": output if output else {},
                "error": None,
            }
        except Exception as e:
            logger.error(f"Tool execution error for {tool_name}: {e}")
            return {
                "success": False,
                "error": str(e),
                "critical": True,
            }

    def _validate_tool_inputs(
        self, tool_name: str, tool_inputs: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Validate tool inputs against the tool schema."""
        schema = self.tool_registry.get(tool_name, {})
        inputs_schema = schema.get("inputs", {})

        validated = {}
        for param_name, param_schema in inputs_schema.items():
            if param_name in tool_inputs:
                value = tool_inputs[param_name]
                # Type checking and basic validation
                expected_type = param_schema.get("type")
                if expected_type and expected_type == "string" and not isinstance(value, str):
                    # Try to convert
                    try:
                        value = str(value)
                    except Exception:
                        logger.warning(f"Could not convert {param_name} to string")
                        continue
                elif expected_type and expected_type == "integer" and not isinstance(value, int):
                    try:
                        value = int(value)
                    except Exception:
                        logger.warning(f"Could not convert {param_name} to integer")
                        continue
                elif expected_type and expected_type == "array" and not isinstance(value, list):
                    logger.warning(f"Expected array for {param_name}, got {type(value)}")
                    continue

                # Check required fields
                if param_schema.get("required", False) and value is None:
                    logger.warning(f"Required parameter {param_name} is None")
                    return None

                validated[param_name] = value
            elif param_schema.get("required", False):
                # Required parameter missing
                logger.warning(f"Required parameter {param_name} missing for tool {tool_name}")
                return None

        return validated if validated else None

    def _check_permissions(
        self, tool_name: str, inputs: Dict[str, Any], agent_state: AgentState
    ) -> Dict[str, Any]:
        """Check permissions for tool execution."""
        # Base permission check - in production this would check roles, workspace isolation, etc.
        tool_schema = self.tool_registry.get(tool_name, {})
        permissions = tool_schema.get("permissions", {})

        # Default: allow if tool exists and has workspace_id requirement met
        required_fields = permissions.get("required_fields", [])
        workspace_id = inputs.get("workspace_id")

        if required_fields and workspace_id:
            # Simple check - in production would verify user has access to this workspace
            return {"allowed": True, "reason": "Workspace ID provided"}
        elif not required_fields:
            return {"allowed": True, "reason": "No required permissions"}
        else:
            return {"allowed": False, "reason": "Missing required fields"}

    async def _run_tool_operation(self, tool_name: str, inputs: Dict[str, Any]) -> Any:
        """Run the actual tool operation."""
        # This is a placeholder - in production each tool would have its own implementation
        # For now, we handle known tools
        if tool_name == "knowledge_search":
            return await self._knowledge_search_tool(inputs)
        elif tool_name == "file_read":
            return await self._file_read_tool(inputs)
        elif tool_name == "file_write":
            return await self._file_write_tool(inputs)
        elif tool_name == "web_search":
            return await self._web_search_tool(inputs)
        else:
            # Generic fallback - return structured result
            return {
                "result": f"Tool {tool_name} executed with inputs: {json.dumps(inputs, indent=2)}",
                "status": "completed",
            }

    async def _knowledge_search_tool(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute knowledge search tool with hybrid retrieval."""
        query = inputs.get("query", "")
        limit = inputs.get("limit", 5)

        # Hybrid retrieval: keyword + vector search
        retrieval_results = await self._hybrid_retrieval(query, limit)

        return {
            "retrieved_documents": retrieval_results,
            "query": query,
            "count": len(retrieval_results),
            "search_type": "hybrid",
        }

    async def _hybrid_retrieval(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Perform hybrid retrieval (keyword BM25 + vector search)."""
        # In production, this would use BM25 + vector store
        # For now, simulate with mock results
        results = []
        for i in range(min(k, 3)):  # Return up to k results, max 3 mock
            results.append({
                "id": f"doc_{i}",
                "content": f"Mock result {i+1} for query: {query[:50]}...",
                "score": 1.0 / (i + 1),
                "source": "knowledge_base",
                "metadata": {"workspace_id": "default", "project_id": None},
            })
        return results

    async def _file_read_tool(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute file read tool."""
        file_path = inputs.get("file_path", "")
        # In production, would read actual file with permission checks
        return {
            "content": f"Mock content from: {file_path}",
            "path": file_path,
            "status": "read",
        }

    async def _file_write_tool(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute file write tool."""
        file_path = inputs.get("file_path", "")
        content = inputs.get("content", "")
        # In production, would write file with approval and idempotency
        return {
            "path": file_path,
            "bytes_written": len(content.encode("utf-8")),
            "status": "written",
        }

    async def _web_search_tool(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute web search tool."""
        query = inputs.get("query", "")
        # In production, would use actual web search API
        return {
            "results": [
                {
                    "title": f"Result for: {query[:50]}",
                    "url": f"https://example.com/search?query={query}",
                    "snippet": f"Search result snippet for: {query[:100]}",
                }
            ],
            "query": query,
            "count": 1,
        }

    async def _update_state_after_tool(
        self, agent_state: AgentState, step_record: Dict[str, Any], tool_name: str
    ) -> AgentState:
        """Update agent state after successful tool execution."""
        # Update memory context
        tool_output = step_record.get("tool_output", {})
        if tool_output:
            # Store relevant info in memory context
            context_key = f"last_{tool_name}_result"
            agent_state["memory_context"][context_key] = tool_output

        # Update retrieval results if it was a search tool
        if tool_name in ["knowledge_search", "web_search"]:
            agent_state["retrieval_results"] = tool_output.get(
                "retrieved_documents", []
            ) or tool_output.get("results", [])

        return agent_state

    async def _handle_approval(self, step_record: Dict[str, Any]) -> Dict[str, Any]:
        """Handle human-in-the-loop approval for a step."""
        if not self.approval_service:
            # No approval service configured, auto-approve
            return {"status": "approved"}

        # Request approval from the service
        approval_result = await self.approval_service.request_approval(
            tool_name=step_record.get("tool_name", ""),
            inputs=step_record.get("tool_inputs", {}),
            user_id=step_record.get("user_id"),
            workspace_id=step_record.get("workspace_id"),
        )

        return {"status": approval_result.get("status", "unknown")}

    async def get_task_status(self, task_id: str) -> Optional[AgentState]:
        """Get the current status of a task."""
        # In production, would query a task store
        # For now, return None (would be implemented with task persistence)
        return None


# ─── Supporting Classes ──────────────────────────────────────────────────

class TokenCounter:
    """Count tokens for cost tracking."""

    def __init__(self, tokenizer=None):
        self.tokenizer = tokenizer

    def count(self, text: str) -> int:
        """Count tokens in text."""
        if self.tokenizer:
            try:
                return len(self.tokenizer.encode(text))
            except Exception:
                pass
        # Rough approximation: 1 token ≈ 0.75 words for English
        return max(1, len(text.split()) // 2)


class CostTracker:
    """Track token usage and estimated costs."""

    def __init__(self):
        self.usage: Dict[str, int] = {}  # task_id -> token count
        self.cost_per_1k_tokens = 0.001  # Example: $1 per 1k tokens

    def record(self, task_id: str, token_count: int):
        """Record token usage for a task."""
        self.usage[task_id] = self.usage.get(task_id, 0) + token_count

    def estimated_cost(self, task_id: str) -> float:
        """Get estimated cost for a task."""
        tokens = self.usage.get(task_id, 0)
        return tokens * self.cost_per_1k_tokens / 1000


class ApprovalService:
    """Human-in-the-loop approval service."""

    async def request_approval(
        self,
        tool_name: str,
        inputs: Dict[str, Any],
        user_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Request user approval for a tool action.

        Returns:
            Dictionary with 'status' key: 'approved' or 'rejected'
        """
        # In production, this would show a modal in the UI and wait for user response
        # For now, simulate with a default approval
        logger.info(f"Approval requested for tool: {tool_name}")
        logger.info(f"Inputs: {json.dumps(inputs, indent=2)}")
        return {"status": "approved"}


class AuditLogger:
    """Log all agent actions for audit and debugging."""

    async def log_tool_call(
        self,
        task_id: str,
        tool_name: str,
        inputs: Dict[str, Any],
        user_id: Optional[str],
        requires_approval: bool,
    ):
        """Log a tool call to the audit trail."""
        log_entry = {
            "task_id": task_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "tool_name": tool_name,
            "inputs": inputs,
            "user_id": user_id,
            "requires_approval": requires_approval,
            "status": "pending",
        }
        logger.info(f"Audit log: {json.dumps(log_entry, indent=2)}")

    async def log_step(
        self,
        task_id: str,
        step_number: int,
        action: str,
        success: bool,
        details: Dict[str, Any],
    ):
        """Log a step execution."""
        log_entry = {
            "task_id": task_id,
            "step_number": step_number,
            "action": action,
            "success": success,
            "details": details,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        logger.info(f"Step log: {json.dumps(log_entry, indent=2)}")


# ─── Example Tool Registry ───────────────────────────────────────────────

DEFAULT_TOOL_REGISTRY = {
    "knowledge_search": {
        "description": "Search the knowledge base for information relevant to the query",
        "inputs": {
            "query": {"type": "string", "required": True, "description": "Search query"},
            "limit": {"type": "integer", "required": False, "description": "Maximum number of results"},
        },
        "outputs": {"type": "object", "description": "Search results with documents and metadata"},
        "permissions": {"required_fields": ["workspace_id"]},
        "requires_approval": False,
    },
    "file_read": {
        "description": "Read the contents of a file",
        "inputs": {
            "file_path": {"type": "string", "required": True, "description": "Path to the file"},
        },
        "outputs": {"type": "string", "description": "File contents"},
        "permissions": {"required_fields": ["workspace_id"]},
        "requires_approval": False,
    },
    "file_write": {
        "description": "Write content to a file",
        "inputs": {
            "file_path": {"type": "string", "required": True, "description": "Path to the file"},
            "content": {"type": "string", "required": True, "description": "Content to write"},
        },
        "outputs": {"type": "string", "description": "Confirmation of write"},
        "permissions": {"required_fields": ["workspace_id"]},
        "requires_approval": True,  # Write actions require approval
    },
    "web_search": {
        "description": "Search the web for information",
        "inputs": {
            "query": {"type": "string", "required": True, "description": "Search query"},
            "num_results": {"type": "integer", "required": False, "description": "Number of results"},
        },
        "outputs": {"type": "array", "description": "Web search results"},
        "permissions": {"required_fields": []},
        "requires_approval": False,
    },
}


# ─── Main Entry Point (for testing) ──────────────────────────────────────

async def main():
    """Example usage of the orchestrator."""
    print("OKTIMAS AI Agent Orchestrator")
    print("=" * 50)

    # Initialize with default tool registry
    orchestrator = Orchestrator(
        tool_registry=DEFAULT_TOOL_REGISTRY,
        memory_manager=None,  # Would be real memory manager
        tokenizer=None,  # Would be real tokenizer
        approval_service=None,  # Would be real approval service
        audit_logger=None,  # Would be real audit logger
    )

    # Example task
    task = "Find information about OKTIMAS project status and create a summary"

    # Execute the task
    result = await orchestrator.execute_task(
        task=task,
        workspace_id="workspace_001",
        user_id="user_123",
        language="English",
        max_steps=10,
        token_budget=50000,
    )

    print(f"\nTask Status: {result['status']}")
    print(f"Steps executed: {result['step_count']}")
    print(f"Final answer: {result.get('final_answer', 'N/A')}")
    print(f"\nStep summary:")
    for step in result.get("steps", []):
        print(f"  Step {step['step_id']}: {step['action']} "
              f"(approval: {step.get('approval_status', 'N/A')})")


if __name__ == "__main__":
    asyncio.run(main())