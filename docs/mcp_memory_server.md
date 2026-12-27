# MCP Memory Server — repo #13 (dual MIT / Apache-2.0)

**Source:** https://github.com/modelcontextprotocol/servers/tree/main/src/memory
**License:** dual MIT / Apache-2.0 (upstream transition), docs CC-BY-4.0 —
verbatim license text in `external/mcp_servers/LICENSE`
**Modules:** `brain/mcp_memory_server.py` (new) + `brain/mcp_servers_layer.py`
(extended) · **Tool:** `mcp_memory` · **Tests:** 19/19 OK

## Gap-check pehle (duplicate nahi)

OKtimas mein pehle se the: `brain/mcp_servers_layer.py` (generic registry:
datetime/echo/reverse/upper/lower/length/uuid/hash) aur `brain/mcp_layer.py`
(context/resources/tools/sessions). **Missing** tha sirf official MCP *memory*
server ka knowledge-graph tool set. Isliye naya module banaya aur **existing**
`BUILTIN_SERVERS` registry mein 9 tools register kiye — `mcp-servers list/invoke`
ab unhe chalata hai.

## 9 tools (upstream parity)

| Tool | Kya |
|---|---|
| `create_entities` | named nodes with entityType + observations |
| `create_relations` | typed edges (missing endpoints auto-create) |
| `add_observations` | append deduped observations |
| `delete_entities` | nodes + unconnected edges |
| `delete_observations` | selected observations |
| `delete_relations` | selected edges |
| `read_graph` | full graph JSON |
| `search_nodes` | name / type / observation match |
| `find_paths` | BFS path, max depth 4 |

## Commands

```
mcpmem check | stats | graph | entities <query> | search <query>
mcpmem add_entity <name> [type] [obs-csv] | relate <from> <rel> <to>
mcpmem observe <name> <text> | paths <from> <to>
mcpmem delete_entity <name> | audit
```

Existing registry se bhi chal sakta hai:
```
mcp-servers list                       # 17 servers (8 + 9 memory)
mcp-servers invoke memory_search_nodes "Nobel"
```

## Tool / Python API

```python
from brain.tool_registry import TOOLS
TOOLS["mcp_memory"]["func"]("create_entities", payload='[{"name":"Ada"}]')
TOOLS["mcp_memory"]["func"]("search_nodes", query="Ada")

from brain import mcp_memory_server as mm
mm.create_entities([{"name": "Marie Curie", "entityType": "person",
                     "observations": ["Physicist"]}])
mm.create_relations([{"from": "Marie Curie", "to": "Warsaw",
                      "relationType": "born_in"}])
mm.find_paths("Warsaw", "Marie Curie")
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_MCP_MEMORY_GRAPH` | `brain/data/mcp_memory_graph.json` |
| `OKTIMAS_MCP_MEMORY_AUDIT` | `brain/data/mcp_memory_audit.jsonl` |

## Safety

- Local-only JSON graph, koi npm/Node process nahi.
- Caps: 5000 entities, 20000 relations, path depth 4.
- Redacted audit via `super_guard.AuditLog`.

## Limitations
- Upstream JSONL persistence nahi — JSON state (atomic).
- No real MCP transport (stdio/SSE) — OKtimas ke apne command/tool bridge.
- `find_paths` bounded BFS, weighted/shortest semantics nahi.

## Verification
```
stub-runner se tests.test_mcp_memory_server -> 19/19 OK
mcp-servers list/invoke se memory tools -> OK
```
