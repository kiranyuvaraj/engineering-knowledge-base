# Example walkthroughs

Each example: **goal, files, run, what to notice, common mistakes, stretch task.**
Run commands from inside the example folder unless stated.

---

## 01 Calculator: your first server and client

**Goal:** the smallest complete MCP loop.
**Files:** `calc_server.py`, `client.py`
**Run:** `cd examples/01_calculator && python client.py`

```python
mcp = FastMCP("Calculator")

@mcp.tool
def divide(a: float, b: float) -> float:
    """Divide a by b and return a / b. Raises an error if b is zero."""
    if b == 0:
        raise ValueError("Division by zero is not allowed")
    return a / b
```

**Notice**
* The client never imports the server. It launches it as a subprocess (stdio) and discovers the tools.
* `divide(10, 0)` reaches the client as a `ToolError`, not a crash.

**Common mistakes:** missing type hints (schema becomes vague), vague docstrings, printing to stdout.
**Stretch:** add `power(a, b)` and `average(numbers: list[float])`; extend the client tests.

---

## 02 Primitives: tools, resources and prompts

**Goal:** know when to use each primitive.
**Files:** `notes_server.py`, `client.py`

```python
@mcp.resource("notes://{title}")      # resource template: the URI contains a parameter
def one_note(title: str) -> str: ...

@mcp.prompt
def summarize_note(title: str) -> str: ...
```

**Notice:** `list_resources` shows static resources while `list_resource_templates` shows parameterised ones.
**Common mistake:** making everything a tool. Read-only context is usually a resource.
**Stretch:** add a `notes://count` resource and an `update_note` tool.

---

## 03 Progress and logging

**Goal:** the server talks to the client **while** a tool is still running.
**Files:** `progress_server.py`, `client.py`

```python
@mcp.tool
async def process_files(count: int, ctx: Context) -> str:
    await ctx.info("Starting")
    await ctx.report_progress(progress=i, total=count)
```

**Notice:** the client registers `log_handler` and `progress_handler` callbacks. This is how long jobs show a progress bar.
**Stretch:** make the tool fail halfway and send a `ctx.error(...)` message first.

---

## 04 HTTP transport

**Goal:** same protocol, different transport.
**Run:** terminal 1 `python http_server.py`, terminal 2 `python client.py`
**Notice:** the server is now independent of the client and listens on `http://127.0.0.1:8765/mcp`.
**Common mistake:** exposing an HTTP server without authentication.
**Stretch:** require a bearer token (see example 06 for the idea).

---

## 05 Web search with an LLM agent

**Goal:** the difference between *you* calling a tool and a *model* deciding to call it.
**Files:** `search_server.py`, `client_direct.py`, `agent_client.py` (needs internet and a Groq key)
**Run:** `python client_direct.py`, then `python agent_client.py`

**Notice**
* `client_direct.py` always calls `web_search`.
* `agent_client.py` gives the agent the tool plus instructions; the **model** chooses whether and how to search.
* The server code is identical in both cases. That is the point of MCP.

**Stretch:** ask the agent a question that does not need search ("what is 2+2?") and check whether it skips the tool.

---

## 06 FinTech with an API-key layer

**Goal:** security that runs before any tool body.
**Files:** `fintech_server.py`, `client.py`

```python
def require_api_key(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        key = kwargs.get("api_key", "")
        if key not in VALID_KEYS:
            return {"error": "Unauthorized", "code": 401}   # tool body never runs
        return func(*args, **kwargs)
    return wrapper
```

**Notice**
* `@mcp.tool` is the outer decorator, `@require_api_key` the inner one, so MCP registers the guarded function.
* The audit log stores a **hash** of the key, never the key.
* Logging goes to a file because stdout belongs to the protocol.

**Common mistakes:** checking the key inside each tool by hand (easy to forget), logging secrets.
**Stretch:** add per-key rate limits, or move the key out of the arguments into HTTP headers (example 04).

---

## 07 Healthcare pipeline: tool chaining

**Goal:** a workflow built from small tools, with an LLM inside one of them.
**Files:** `healthcare_server.py`, `client.py`
**Flow:** `get_patient_vitals` -> `flag_abnormal_vitals` -> `generate_clinical_note` (LLM) -> `schedule_followup`

**Notice**
* Each tool does one job and returns structured data the next step can use.
* The client maps `Normal / Warning / Critical` to `routine / urgent / emergency`.
* Without an API key the note falls back to a template, so the pipeline still runs.
* All data is simulated; this is not medical software.

**Stretch:** add a tool that checks drug-allergy conflicts; add a unit test per threshold.

---

## 08 E-learning: server-side state

**Goal:** sessions that remember things between calls.
**Files:** `elearning_server.py`, `client.py`

```python
SESSIONS: dict[str, dict] = {}   # lives as long as the server process
```

**Notice**
* `ask_question` returns only the question and options; the **correct answer stays on the server**.
* `end_session` removes the session, so calling it again returns an error.
* A new client connection starts a new server process with empty state.

**Common mistake:** assuming state survives restarts. It does not unless you persist it.
**Stretch:** save sessions to a JSON file or SQLite so they survive a restart.

---

## 09 Supply chain: multiple agents, one server

**Goal:** least privilege and orchestration.
**Files:** `supply_chain_server.py`, `test_tools.py`, `agents_client.py`
**Run:** `python test_tools.py` first (no key), then `python agents_client.py` (Groq key).

```mermaid
flowchart LR
    R[Risk Agent] --> T1[fetch_supplier_risk]
    I[Inventory Agent] --> T2[check_inventory_levels]
    L[Logistics Agent] --> T3[get_logistics_status]
    O[Orchestrator] --> T4[generate_executive_brief]
```

**Notice**
* One server, four tools. `include_tools` gives each agent only its own.
* The orchestrator calls `generate_executive_brief`, which itself calls an LLM inside the server.
* Business rules are deterministic and tested (risk above 70, stock below reorder point, delayed shipments).

**Stretch:** run the three agents in parallel with `asyncio.gather`; add a fourth agent for cost analysis.
