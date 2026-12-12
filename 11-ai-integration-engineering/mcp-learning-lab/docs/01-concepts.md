# MCP concepts

## The problem

An LLM only produces text. To do useful work (search, query a database, call an API) it needs **tools**.
Without a standard, every model and every tool pair needs custom glue code. With 5 models and 20
systems that is up to 100 integrations, each with its own auth, error handling and maintenance.

**MCP (Model Context Protocol)** is an open protocol that standardises how an AI application discovers and
uses external capabilities. Build a tool once as an MCP server and any compatible client can use it.
The common analogy is USB-C: one port instead of a cable per device.

## Roles

```mermaid
flowchart LR
    U[User] --> H
    subgraph H [Host application]
        L[LLM] <--> C[MCP client]
    end
    C <-- "JSON-RPC over stdio or HTTP" --> S1[MCP server A]
    C <-- "JSON-RPC over stdio or HTTP" --> S2[MCP server B]
    S1 --> D1[(Database)]
    S2 --> D2[External API]
```

* **Host:** the application the user interacts with (chat app, IDE, your script).
* **Client:** lives inside the host and keeps one connection to one server.
* **Server:** exposes capabilities and runs the real code.
* The **LLM never talks to the server directly**. The client carries messages between them.

## The three primitives

| Primitive | Purpose | Controlled by | Example in this repo |
|-----------|---------|---------------|----------------------|
| **Tool** | Do something (run code, call an API) | the model | `add`, `web_search`, `add_note` |
| **Resource** | Read data identified by a URI | the application | `notes://all`, `notes://{title}` |
| **Prompt** | Reusable prompt template | the user | `summarize_note(title)` |

Rule of thumb: if it has side effects or needs the model to decide, it is a **tool**; if it is data to read
as context, it is a **resource**; if it is a ready-made instruction, it is a **prompt**.

## Lifecycle of a session

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: initialize (protocol version, client info)
    S-->>C: capabilities (tools, resources, prompts), server info
    C->>S: notifications/initialized
    C->>S: tools/list
    S-->>C: tool names, descriptions, JSON Schemas
    Note over C: LLM picks a tool and arguments
    C->>S: tools/call {name, arguments}
    S-->>C: result or error
    Note over C: result goes back to the LLM
```

## Why schemas matter

Each tool is advertised with a JSON Schema built from the function signature. That gives you:
1. the model knows exactly which arguments exist and which are required,
2. the server rejects malformed input before your code runs,
3. descriptions (from docstrings) are the main signal the model uses to pick a tool, so write them carefully.

## Transports

| | stdio | HTTP |
|---|-------|------|
| How it starts | client launches the server as a subprocess | server runs on its own at a URL |
| Who can connect | one local client | many remote clients |
| Typical use | local tools, IDEs, tests | shared or remote services |
| Gotcha | never `print()` to stdout, it is the protocol channel | needs real authentication |

## Errors

Two kinds:
* **Protocol errors:** malformed request, unknown tool.
* **Tool errors:** the tool ran but failed (for example divide by zero). The client sees a `ToolError` and the
  agent can read the message and try something else, so write messages that say what to do next.

Business outcomes that are not exceptions (for example "unauthorised key") can be returned as structured data
instead, which is the pattern used in example 06.

## State

A stdio server is a process. Anything it keeps in memory (like the sessions in example 08) lives for the
life of that connection and disappears when the client disconnects. Persistent state needs a database or file.

## Security checklist

* **Authenticate** callers (API key, OAuth) before running tools.
* **Authorise** per tool and per role (least privilege).
* **Validate** inputs; never trust arguments just because an LLM produced them.
* **Log** every call, but hash or omit secrets and personal data.
* **Rate limit**, because agents can loop.
* Treat tool output as untrusted: it can contain **prompt injection** aimed at the model.
* Make destructive actions require human confirmation.

## Agents and MCP

An **agent** is an LLM in a loop: think, pick a tool, observe the result, repeat until done.
MCP is the standard tool layer underneath. In example 09 several agents share one MCP server, and
`include_tools` limits which tools each agent can see.

## What MCP does not do

MCP standardises **connectivity**. It does not guarantee that the model chooses the right tool, passes the
right arguments, or interprets results correctly, and it does not secure your server for you.
Evaluation, guardrails and access control are separate work.
