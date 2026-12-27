"""Durable, human-approved workflow orchestration for task contracts."""

import operator
import os
from typing import Annotated, TypedDict

os.environ.setdefault("LANGGRAPH_STRICT_MSGPACK", "true")

# SqliteSaver ko module-level import NAHI karte: kuch envs me langgraph
# checkpoint serde langchain-core ke version saath mismatch deta hai (Reviver
# TypeError) — optional integration ko module import nahi toorna chahiye.
# Import function ke andar (use ke waqt) hota hai.


def _sqlite_saver(conn_string):
    """SqliteSaver ka lazy import + factory (checkpoint use ke waqt hi load)."""
    from langgraph.checkpoint.sqlite import SqliteSaver

    return SqliteSaver.from_conn_string(conn_string)


def _lg_graph():
    """LangGraph graph imports lazy — langgraph package kabhi module import na
    toore (is env me langgraph↔langchain-core version mismatch serde import par
    TypeError deta hai). Graph use ke waqt hi load hota hai."""
    from langgraph.graph import END, START, StateGraph

    return END, START, StateGraph


from brain.agent_runtime import STEP_BLOCKED, STEP_FAILED, STEP_PENDING


class ContractWorkflowState(TypedDict, total=False):
    contract_id: str
    step_number: int
    approved: bool
    reason: str
    evidence: str
    message: str


class _BatchState(TypedDict, total=False):
    """Wave 5 batch graph state — parallel fan-out reducers.

    Alag state type: main approval graph ka `message: str` contract
    untouched rehta hai; batch graph mein parallel process_step nodes
    apni values LIST mein append karte hain.
    """
    contract_id: str
    approved: bool
    detail: str
    step_number: Annotated[list[int], operator.add]
    message: Annotated[list[str], operator.add]


class ContractWorkflow:
    """Run contract steps through durable LangGraph approval interrupts."""

    def __init__(self, runtime, checkpoint_path=None):
        self.runtime = runtime
        self.checkpoint_path = checkpoint_path or os.path.join(
            os.path.dirname(__file__), "langgraph_checkpoints.sqlite3"
        )

    def _build_graph(self, checkpointer):
        END, START, StateGraph = _lg_graph()
        workflow = StateGraph(ContractWorkflowState)

        def request_approval(state):
            from langgraph.types import interrupt

            contract = self.runtime._contracts().get(state["contract_id"])
            if contract is None:
                raise ValueError("Task contract no longer exists.")

            pending = [
                (index, step)
                for index, step in enumerate(contract.get("plan", []), 1)
                if step.get("status") == STEP_PENDING
            ]
            if not pending:
                return {"message": self._completion_message(contract)}

            number, step = pending[0]
            decision = interrupt({
                "kind": "contract_step_approval",
                "contract_id": state["contract_id"],
                "step_number": number,
                "step": step["step"],
                "prompt": "Is step ko approve karke complete mark karna hai?",
            })
            if not isinstance(decision, dict) or not isinstance(
                decision.get("approved"), bool
            ):
                raise ValueError("Workflow approval must include a boolean 'approved'.")

            return {
                "step_number": number,
                "approved": decision["approved"],
                "reason": str(decision.get("reason", ""))[:500],
                "evidence": str(decision.get("evidence", ""))[:1000],
            }

        def record_decision(state):
            contract_id = state["contract_id"]
            number = str(state["step_number"])
            if state["approved"]:
                note = state.get("evidence") or None
                slot, message = self.runtime.complete_step(
                    contract_id, number, note=note
                )
            else:
                reason = state.get("reason") or "Human approval was declined."
                slot, message = self.runtime.block_step(
                    contract_id, number, reason
                )
            if slot is None:
                raise RuntimeError(f"Could not record workflow decision: {message}")
            return {"message": message}

        def next_step(state):
            contract = self.runtime._contracts().get(state["contract_id"])
            if contract is None:
                raise ValueError("Task contract no longer exists.")
            if any(
                step.get("status") == STEP_PENDING
                for step in contract.get("plan", [])
            ):
                return "request_approval"
            return "finish"

        def finish(state):
            contract = self.runtime._contracts().get(state["contract_id"])
            if contract is None:
                raise ValueError("Task contract no longer exists.")
            return {"message": self._completion_message(contract)}

        workflow.add_node("request_approval", request_approval)
        workflow.add_node("finish", finish)
        # Wave 5 — RetryPolicy: record_decision par transient DB/runtime
        # errors par automatic retry (exponential backoff, SDK native).
        try:
            from langgraph.types import RetryPolicy
            retry = RetryPolicy(max_attempts=3, initial_interval=0.3)
            workflow.add_node("record_decision", record_decision, retry=retry)
        except (ImportError, TypeError):
            workflow.add_node("record_decision", record_decision)
        workflow.add_edge(START, "request_approval")
        workflow.add_edge("request_approval", "record_decision")
        workflow.add_conditional_edges(
            "record_decision",
            next_step,
            {
                "request_approval": "request_approval",
                "finish": "finish",
            },
        )
        workflow.add_edge("finish", END)
        return workflow.compile(checkpointer=checkpointer)

    def batch_approve(self, contract_id, approved, detail=""):
        """Wave 5 — Send parallel fan-out: SAARE pending steps ek hi graph
        run mein process (har step ka apna interrupt node).

        Normal start/resume ek waqt mein ek step karta hai (safety);
        batch_approve tab jab Hassan already blanket decision de chuka ho.
        """
        contract = self.runtime._contracts().get(contract_id)
        if contract is None:
            return f"❌ Contract '{contract_id}' nahi mila."
        pending = [
            (index, step)
            for index, step in enumerate(contract.get("plan", []), 1)
            if step.get("status") == STEP_PENDING
        ]
        if not pending:
            return self._completion_message(contract)

        os.makedirs(os.path.dirname(os.path.abspath(self.checkpoint_path)), exist_ok=True)
        config = {"configurable": {"thread_id": f"contract-batch:{contract_id}"}}
        from langgraph.types import Send

        with _sqlite_saver(self.checkpoint_path) as checkpointer:
            graph = self._build_batch_graph(checkpointer)
            # Send fan-out: har pending step ka payload COMPLETE ho (Send
            # input invoke-input ko override karta hai, merge nahi karta)
            sends = [Send("process_step", {
                "contract_id": contract_id,
                "approved": approved,
                "detail": detail,
                "step_number": n,
                "step": step,
            }) for n, step in pending]
            result = graph.invoke(
                {"contract_id": contract_id,
                 "approved": approved,
                 "detail": detail,
                 "__fan_out__": sends},
                config,
            )
            # Wave 5 reducer — message ab LIST hai (parallel branches joined)
            joined = "\n".join(str(m) for m in (result.get("message") or [])
                               if m)
            return joined or "Batch complete."

    def _build_batch_graph(self, checkpointer):
        """Parallel batch graph — Send se har pending step ka node."""
        END, START, StateGraph = _lg_graph()
        workflow = StateGraph(_BatchState)

        def process_step(state):
            contract_id = state["contract_id"]
            number = str(state["step_number"])
            approved = state.get("approved", False)
            detail = state.get("detail", "")
            if approved:
                slot, message = self.runtime.complete_step(
                    contract_id, number, note=detail or None
                )
            else:
                slot, message = self.runtime.block_step(
                    contract_id, number, reason=detail or "Batch rejection."
                )
            return {
                # Wave 5 — SIRF reducer keys likho (parallel branches ne
                # contract_id/approved/detail duplicate-update nahi karni)
                "message": [message],
                "step_number": [int(state["step_number"])],
            }

        def summarize(state):
            contract = self.runtime._contracts().get(state["contract_id"])
            if contract is None:
                raise ValueError("Task contract no longer exists.")
            return {"message": [self._completion_message(contract)]}

        from langgraph.types import Send  # local import — graph builder scope

        def fan_out(state):
            return state.get("__fan_out__") or [Send("process_step", state)]

        workflow.add_node("process_step", process_step)
        workflow.add_node("summarize", summarize)
        workflow.add_conditional_edges(
            START,
            fan_out,
            ["process_step"],
        )
        workflow.add_edge("process_step", "summarize")
        workflow.add_edge("summarize", END)
        return workflow.compile(checkpointer=checkpointer)

    @staticmethod
    def _completion_message(contract):
        plan = contract.get("plan", [])
        done = sum(step.get("status") == "done" for step in plan)
        blocked = sum(
            step.get("status") in (STEP_BLOCKED, STEP_FAILED) for step in plan
        )
        message = (
            f"✅ Workflow ke tamam pending steps process ho gaye "
            f"({done}/{len(plan)} done)."
        )
        if blocked:
            message += f" {blocked} blocked/failed step(s) review ke liye baqi hain."
        return message

    def _invoke(self, contract_id, command=None):
        os.makedirs(os.path.dirname(os.path.abspath(self.checkpoint_path)), exist_ok=True)
        config = {"configurable": {"thread_id": f"contract:{contract_id}"}}
        with _sqlite_saver(self.checkpoint_path) as checkpointer:
            graph = self._build_graph(checkpointer)
            if command is None:
                snapshot = graph.get_state(config)
                if snapshot.next:
                    return (
                        f"⏸️ {contract_id} workflow pehle se approval ka intezar kar "
                        "raha hai; 'contract graph resume' use karein."
                    )
                result = graph.invoke({"contract_id": contract_id}, config)
            else:
                snapshot = graph.get_state(config)
                if not snapshot.next:
                    return (
                        f"❌ {contract_id} ke liye koi pending graph approval nahi. "
                        "'contract graph start' se workflow shuru karein."
                    )
                result = graph.invoke(command, config)

        interrupts = result.get("__interrupt__", ())
        if interrupts:
            request = interrupts[0].value
            return (
                f"⏸️ {request['contract_id']} approval required — "
                f"step #{request['step_number']}: {request['step']}\n"
                f"   Approve: contract graph resume {request['contract_id']} approve "
                "[evidence]\n"
                f"   Reject : contract graph resume {request['contract_id']} reject "
                "[reason]"
            )
        return result.get("message", "Workflow checkpoint saved.")

    def start(self, contract_id):
        contract = self.runtime._contracts().get(contract_id)
        if contract is None:
            return f"❌ Contract '{contract_id}' nahi mila."
        return self._invoke(contract_id)

    def resume(self, contract_id, approved, detail=""):
        from langgraph.types import Command

        contract = self.runtime._contracts().get(contract_id)
        if contract is None:
            return f"❌ Contract '{contract_id}' nahi mila."
        decision = {"approved": approved}
        if approved and detail:
            decision["evidence"] = detail
        elif detail:
            decision["reason"] = detail
        return self._invoke(
            contract_id,
            Command(resume=decision),
        )
