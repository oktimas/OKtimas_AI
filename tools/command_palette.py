#!/usr/bin/env python
"""
Command Palette v1.0 - Quick Command Launcher.

Professional command palette implementation supporting:
- Command registration with description and scopes
- Fuzzy (subsequence) search ranking
- Permission-gated execution (callable gate support)
- Execution audit trail and statistics
- Integration with observability
"""

from dataclasses import dataclass, field
import time
import uuid
from typing import Any, Callable, Dict, List, Optional


@dataclass
class PaletteCommand:
    """Represents a registered palette command."""
    command_id: str
    name: str
    description: str
    handler: Optional[Callable[..., Any]] = None
    scopes: List[str] = field(default_factory=list)
    aliases: List[str] = field(default_factory=list)
    enabled: bool = True
    run_count: int = 0
    last_run: Optional[float] = None


@dataclass
class PaletteResult:
    """Result of a palette execution."""
    command_id: str
    name: str
    ok: bool
    output: Any = None
    error: str = ""
    elapsed_ms: float = 0.0
    blocked: bool = False


class CommandPalette:
    """Professional Command Palette implementation supporting:
    - Command registration with description and scopes
    - Fuzzy search ranking
    - Permission-gated execution
    - Execution audit trail and statistics
    """

    def __init__(self, permission_gate: Optional[Callable[[PaletteCommand], bool]] = None,
                 observability=None):
        self.commands: Dict[str, PaletteCommand] = {}
        self.permission_gate = permission_gate
        self.observability = observability
        self.history: List[PaletteResult] = []
        self.max_history = 500

    def set_permission_gate(self, gate: Callable[[PaletteCommand], bool]):
        self.permission_gate = gate

    def set_observability(self, observability):
        self.observability = observability

    def register(self, name: str, description: str, handler: Optional[Callable[..., Any]] = None,
                 scopes: Optional[List[str]] = None, aliases: Optional[List[str]] = None) -> PaletteCommand:
        """Register a command. Name must be unique."""
        key = name.strip().lower()
        if not key:
            raise ValueError("Command name required")
        if key in self.commands and self.commands[key].name != name:
            raise ValueError("Command already registered: %s" % name)
        cmd = PaletteCommand(
            command_id=str(uuid.uuid4()),
            name=name,
            description=description,
            handler=handler,
            scopes=scopes or [],
            aliases=aliases or [],
        )
        self.commands[key] = cmd
        return cmd

    def unregister(self, name: str) -> bool:
        key = name.strip().lower()
        if key in self.commands:
            del self.commands[key]
            return True
        return False

    def _fuzzy_score(self, needle: str, haystack: str) -> int:
        """Subsequence match score. 0 = no match, higher = better."""
        needle = needle.lower()
        haystack = haystack.lower()
        if not needle:
            return 1
        if haystack.startswith(needle):
            return 100 + len(needle)
        if needle in haystack:
            return 60 + len(needle)
        # subsequence
        i = 0
        for ch in haystack:
            if i < len(needle) and ch == needle[i]:
                i += 1
        if i == len(needle):
            return 30
        return 0

    def search(self, query: str, limit: int = 10) -> List[PaletteCommand]:
        """Fuzzy search across name, aliases, description."""
        scored: List[tuple] = []
        for cmd in self.commands.values():
            if not cmd.enabled:
                continue
            scores = [self._fuzzy_score(query, cmd.name)]
            scores.extend(self._fuzzy_score(query, a) for a in cmd.aliases)
            best = max(scores) if scores else 0
            desc_score = self._fuzzy_score(query, cmd.description)
            total = best * 2 + desc_score
            if total > 0:
                scored.append((total, cmd))
        scored.sort(key=lambda t: t[0], reverse=True)
        return [cmd for _, cmd in scored[:limit]]

    def execute(self, name: str, *args, **kwargs) -> PaletteResult:
        """Execute a command with permission gating and audit logging."""
        key = name.strip().lower()
        cmd = self.commands.get(key)
        start = time.time()

        if cmd is None:
            res = PaletteResult(command_id="", name=name, ok=False, error="Unknown command: %s" % name)
            self._record(res)
            return res

        if not cmd.enabled:
            res = PaletteResult(command_id=cmd.command_id, name=cmd.name, ok=False, error="Command disabled")
            self._record(res)
            return res

        if self.permission_gate is not None and not self.permission_gate(cmd):
            res = PaletteResult(command_id=cmd.command_id, name=cmd.name, ok=False,
                                error="Permission denied for scopes: %s" % ",".join(cmd.scopes),
                                blocked=True)
            self._record(res)
            return res

        if cmd.handler is None:
            res = PaletteResult(command_id=cmd.command_id, name=cmd.name, ok=False,
                                error="Command has no handler")
            self._record(res)
            return res

        try:
            output = cmd.handler(*args, **kwargs)
            cmd.run_count += 1
            cmd.last_run = time.time()
            res = PaletteResult(
                command_id=cmd.command_id,
                name=cmd.name,
                ok=True,
                output=output,
                elapsed_ms=round((time.time() - start) * 1000, 2),
            )
        except Exception as e:
            res = PaletteResult(
                command_id=cmd.command_id,
                name=cmd.name,
                ok=False,
                error="%s: %s" % (type(e).__name__, e),
                elapsed_ms=round((time.time() - start) * 1000, 2),
            )
        self._record(res)
        return res

    def _record(self, result: PaletteResult) -> None:
        self.history.append(result)
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
        if self.observability:
            self.observability.increment_counter("palette_exec_total")
            if result.ok:
                self.observability.increment_counter("palette_ok")
            if result.blocked:
                self.observability.increment_counter("palette_blocked")
            if not result.ok and not result.blocked:
                self.observability.increment_counter("palette_errors")

    def get_stats(self) -> Dict[str, Any]:
        total = len(self.history)
        return {
            "registered_commands": len(self.commands),
            "executions": total,
            "ok": sum(1 for r in self.history if r.ok),
            "errors": sum(1 for r in self.history if not r.ok and not r.blocked),
            "blocked": sum(1 for r in self.history if r.blocked),
            "top_commands": sorted(
                [(c.name, c.run_count) for c in self.commands.values() if c.run_count > 0],
                key=lambda t: t[1], reverse=True,
            )[:5],
        }

    def list_commands(self, include_disabled: bool = False) -> List[PaletteCommand]:
        return [c for c in self.commands.values() if include_disabled or c.enabled]

    def enable_command(self, name: str, enabled: bool = True) -> bool:
        cmd = self.commands.get(name.strip().lower())
        if not cmd:
            return False
        cmd.enabled = enabled
        return True


def build_default_palette(observability=None) -> CommandPalette:
    """Build a default palette with common built-in commands."""
    palette = CommandPalette(observability=observability)

    palette.register("status", "Show system status", lambda: "OKTIMAS online", ["read"])
    palette.register("help", "List available commands", lambda: "Use search() to find commands", ["read"])
    palette.register("health", "Show health summary", lambda: {"status": "healthy"}, ["read"])
    palette.register("clear", "Clear history placeholder", lambda: "cleared", ["read"])
    return palette


if __name__ == "__main__":
    print("=== Command Palette Test ===")
    palette = build_default_palette()

    print("Registered: %d commands" % len(palette.list_commands()))
    hits = palette.search("stat")
    print("Search 'stat': %s" % [c.name for c in hits])

    r1 = palette.execute("status")
    print("Execute status: ok=%s output=%s" % (r1.ok, r1.output))

    # Permission gating test
    denied = CommandPalette(permission_gate=lambda cmd: "danger" not in cmd.scopes)
    denied.register("rm", "Delete stuff", lambda: "deleted", ["danger"])
    r2 = denied.execute("rm")
    print("Gated execute rm: blocked=%s error=%s" % (r2.blocked, r2.error))

    print("Stats: %s" % palette.get_stats())
    print("=== Command Palette Test Complete ===")
