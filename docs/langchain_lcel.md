# LangChain LCEL Layer — repo #14 (MIT)

**Source:** https://github.com/langchain-ai/langchain (`libs/langchain`)
**License:** MIT (© LangChain, Inc.) — `external/langchain/LICENSE` + ORIGIN.md
**Module:** `brain/langchain_lcel.py` · **Tool:** `lcel` · **Tests:** 20/20 OK

## Gap-check pehle (duplicate nahi)

`brain/langchain_layer.py` pehle sehai: templates, chains, seq, @tool, ReAct,
parsers, memory, retrieval. **Missing** tha: **LCEL Runnable protocol**. Ye
module sirf wo gap bharti hai — purane chains/tools/memory dobara nahi banaye.

## Kya aaya

| LCEL | Native |
|---|---|
| `Runnable.invoke / batch / stream / pipe` | same, `|` operator bhi |
| `RunnableLambda`, `RunnablePassthrough` | same |
| `RunnableParallel`, `RunnableAssign`, `RunnableSequence` | same |
| `StrOutputParser`, `JsonOutputParser`, `ListOutputParser` | same |
| Callbacks | `CallbackManager` (on_chain_start/end/error, on_tool_*) + audit |
| Pipeline spec JSON se banana | `build_from_spec` + register/run |

**Reuse:** `from_chain(name)` aur `from_template(name)` existing
`langchain_layer` ke chains/templates ko Runnables mein wrap karte hain.

## Commands

```
lcel check | stats | ops | pipelines
lcel register <name> <json-spec>
lcel run <name> <input> | lcel demo <input> | lcel stream <input>
lcel audit [n]
```

JSON spec example:
```json
[{"type":"lambda","op":"prefix"},
 {"type":"lambda","op":"upper"},
 {"type":"parser","kind":"str"}]
```

## Python API

```python
from brain import langchain_lcel as L

p = (L.RunnableLambda(str.upper, "upper")
     | L.RunnablePassthrough()
     | L.StrOutputParser())
print(p.invoke("hello"))        # HELLO
print(p.batch(["a", "b"]))      # ['A', 'B']
print("".join(p.stream("hi")))  # HI

par = L.RunnableParallel({"up": L.RunnableLambda(str.upper),
                          "len": L.RunnableLambda(len)})
print(par.invoke("abc"))        # {'up': 'ABC', 'len': 3}

L.register_pipeline("p1", [{"type": "lambda", "op": "upper"}])
print(L.run_pipeline("p1", "ok"))

from brain import langchain_layer  # existing
langchain_layer.template_create("g", "Hi {input}")
print(L.from_template("g").invoke("Hassan"))
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["lcel"]["func"]("demo", text="age")
TOOLS["lcel"]["func"]("run", name="p1", text="hello")
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_LCEL_STATE` | `brain/data/langchain_lcel_state.json` |
| `OKTIMAS_LCEL_AUDIT` | `brain/data/langchain_lcel_audit.jsonl` |

## Safety
- Local-only, koi LLM/network/'langchain' hard dependency nahi.
- Caps: 100k chars/input; callbacks audit redacted.
- Invalid pipeline spec clean error return karta hai (raise nahi).

## Limitations
- `stream()` word-level chunking hai (true token streaming nahi).
- `RunnableParallel` sequential execution (async concurrency nahi).
- `with_config` limited config merge; full LangChain config schema nahi.

## Verification
```
stub-runner se tests.test_langchain_lcel -> 20/20 OK
tool `lcel` registered · `lcel` master-brain route present
```
