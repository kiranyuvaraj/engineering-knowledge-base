# Protocol walkthrough

Run it yourself and compare:

```bash
python tools/raw_protocol_demo.py
```

The script starts `examples/02_primitives_notes/notes_server.py` and talks to it by hand, with no MCP library
on the client side. Messages below are abridged output from that script.

**JSON-RPC in one paragraph.** A *request* has an `id`, a `method` and `params`, and receives a *response*
with the same `id`. A *notification* has no `id` and receives no response.

## 1. initialize (request)

```json
{"jsonrpc": "2.0", "id": 1, "method": "initialize",
 "params": {"protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "raw-demo", "version": "0.1"}}}
```

Server reply: its protocol version, `serverInfo` (name, version) and **capabilities**, here
`tools`, `resources`, `prompts` and `logging`. The client now knows what it may ask for.

## 2. notifications/initialized (notification)

```json
{"jsonrpc": "2.0", "method": "notifications/initialized"}
```

No `id`, so no reply. It means "handshake complete, you can start".

## 3. tools/list

```json
{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
```

Reply (abridged): one entry per tool.

```json
{"name": "add_note",
 "description": "Create or overwrite a note.",
 "inputSchema": {"type": "object",
                 "properties": {"title": {"type": "string"}, "text": {"type": "string"}},
                 "required": ["title", "text"]}}
```

Notice how the **docstring became the description** and the **type hints became the schema**.
This is the information the LLM uses to decide what to call.

## 4. tools/call

```json
{"jsonrpc": "2.0", "id": 3, "method": "tools/call",
 "params": {"name": "add_note", "arguments": {"title": "demo", "text": "written via raw JSON-RPC"}}}
```

The reply contains the tool output as `content` (text blocks) and, for typed tools, `structuredContent`.
A failed tool returns a result with `isError: true` and the message in `content`, so the model can read it.

## 5. resources/read

```json
{"jsonrpc": "2.0", "id": 4, "method": "resources/read", "params": {"uri": "notes://all"}}
```

Returns the resource text. Compare this with a tool: no arguments schema, just a URI.

## Things to try

1. Change a docstring in `notes_server.py` and watch the `description` change in step 3.
2. Add a parameter with a default value; see how `required` changes.
3. Send `tools/call` with a wrong argument name and read the error.
4. Add `print("hello")` to the server and see what happens (stdout is the protocol channel, so stray output can corrupt the stream).
