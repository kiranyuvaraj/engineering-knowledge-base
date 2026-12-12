# MCP Learning Lab

A hands-on way to learn the **Model Context Protocol (MCP)** in Python: concept notes, nine runnable
examples (from a four-function calculator to a multi-agent supply-chain system), exercises, interview
questions and automated tests. Each example is a self-contained MCP server plus a client.

## Start here

| I want to... | Go to |
|--------------|-------|
| Follow a guided order | [docs/00-learning-path.md](docs/00-learning-path.md) |
| Understand the ideas | [docs/01-concepts.md](docs/01-concepts.md) |
| See the real protocol messages | [docs/02-protocol-walkthrough.md](docs/02-protocol-walkthrough.md) |
| Understand each example | [docs/03-assignment-walkthroughs.md](docs/03-assignment-walkthroughs.md) |
| Revise the theory | [docs/04-theory-answers.md](docs/04-theory-answers.md) |
| Prepare for interviews | [docs/05-interview-qa.md](docs/05-interview-qa.md) |
| Look something up | [docs/06-glossary-cheatsheet.md](docs/06-glossary-cheatsheet.md) |
| Practise | [docs/07-exercises.md](docs/07-exercises.md) |
| Read my own takeaways | [docs/my-notes.md](docs/my-notes.md) |

> Built while studying generative and agentic AI. All data is mocked so everything runs offline;
> LLM features (Groq) are optional and have deterministic fallbacks.

## What is MCP in one minute

MCP is an open protocol (JSON-RPC 2.0) that lets an AI application discover and call **tools**, read
**resources** and use **prompts** exposed by an **MCP server**, with one standard instead of a custom
integration per model and per tool.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent (LLM + MCP client)
    participant S as MCP server
    U->>A: question
    A->>S: initialize / tools/list
    S-->>A: tool names, descriptions, JSON schemas
    A->>A: LLM picks a tool + arguments
    A->>S: tools/call
    S-->>A: result (or structured error)
    A->>U: final answer grounded in the result
```

Run `python tools/raw_protocol_demo.py` to watch the actual JSON-RPC messages.

## Examples

| # | Folder | MCP concept | Highlights |
|---|--------|-------------|------------|
| 01 | `01_calculator` | Tools, schemas, error handling | typed tools, client test-suite, divide-by-zero as a `ToolError` |
| 02 | `02_primitives_notes` | **Tools + Resources + Prompts** | static resource, URI template (`notes://{title}`), prompt template |
| 03 | `03_progress_logging` | Server-to-client notifications | live log messages and progress during a running tool |
| 04 | `04_http_transport` | stdio vs **HTTP** transport | same protocol, server running independently at a URL |
| 05 | `05_web_search_agent` | Wrapping a toolkit; **LLM agent uses MCP tools** | Agno agent + Groq + DuckDuckGo search tool |
| 06 | `06_fintech_auth_middleware` | **Auth middleware**, auditing | API-key decorator, `{"error":"Unauthorized","code":401}`, audit log with hashed keys |
| 07 | `07_healthcare_pipeline` | **Tool chaining**, LLM inside a tool | vitals, threshold flags, SOAP note, urgency-based scheduling (simulated data) |
| 08 | `08_stateful_elearning` | **Server-side session state** | session lifecycle, LLM-generated quiz, correct answers never sent to the client |
| 09 | `09_supply_chain_multi_agent` | **Multi-agent orchestration** | 3 specialist agents + orchestrator share one server; per-agent tool filtering |

### Example 09 architecture

```mermaid
flowchart LR
    subgraph Agents [Agno agents]
        R[Risk Agent]
        I[Inventory Agent]
        L[Logistics Agent]
        O[Orchestrator]
    end
    subgraph Server [MCP server: supply_chain_server.py]
        T1[fetch_supplier_risk]
        T2[check_inventory_levels]
        T3[get_logistics_status]
        T4[generate_executive_brief]
    end
    R --> T1
    I --> T2
    L --> T3
    O --> T4
    T4 -. calls .-> LLM[(Groq LLM)]
```

Each agent only sees the tools it needs (`include_tools`), so the shared server stays the single
tool layer while access is limited per agent.

## Quick start

```bash
git clone <this repo> && cd mcp-learning-lab
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest -q                                            # 15 tests, no API key or network needed

cd examples/01_calculator && python client.py        # the client starts the server itself
```

Optional LLM features: copy `.env.example` to `.env` and add a free [Groq](https://console.groq.com) key.
Without it, examples 07 to 09 use template output and the agent scripts in 05 and 09 ask for the key.

Explore any server by hand:

```bash
python tools/interactive_client.py examples/02_primitives_notes/notes_server.py
mcp> tools
mcp> call add_note {"title":"a","text":"hello"}
mcp> read notes://a
```

## Design decisions

* **Clients start servers over stdio**, so each example runs with one command. Servers never print to
  stdout (it is the protocol channel); the FinTech server logs to a file instead.
* **Tool errors vs business errors:** unexpected failures raise (`ToolError` on the client); expected
  outcomes such as an unauthorised key return a structured payload the agent can reason about.
* **Secrets:** API keys are hashed in audit logs; the raw key never reaches disk.
* **Testability:** servers are plain modules; tests call them through a real MCP client connected
  in-memory (`tests/`), and the LLM is disabled in tests so results are deterministic.
* **Graceful degradation:** `examples/common/llm_utils.py` falls back to templates when no key is set.

## Limitations and next steps

* Data is mocked; a real version would sit on a database or live APIs.
* Authentication is a demo (keys in an env var). Production would use OAuth and per-user scopes.
* Examples use stdio for simplicity; only 04 demonstrates HTTP, without authentication.
* Ideas: a PHP MCP client calling these servers, persistent session storage, retries and timeouts
  around LLM calls, evaluation of agent tool selection.

## Project layout

```
docs/            concept notes, walkthroughs, interview Q&A, exercises
examples/        nine examples (server + client each) and common/ helpers
tests/           pytest suite using in-memory MCP clients
tools/           raw JSON-RPC demo and an interactive client
.gitlab-ci.yml   runs the test suite on every push
```

## License

MIT
