"""
Shows what REALLY travels between an MCP client and server.
No fastmcp client here: we start the server as a subprocess and talk JSON-RPC 2.0
by hand over its stdin/stdout (one JSON message per line).

Run:  python raw_protocol_demo.py
"""
import json, subprocess, sys
from pathlib import Path

server = subprocess.Popen(
    [sys.executable, str(Path(__file__).resolve().parent.parent / "examples/02_primitives_notes/notes_server.py")],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)

_next_id = 0


def send(obj):
    print(f"\nCLIENT -> SERVER\n{json.dumps(obj, indent=2)}")
    server.stdin.write(json.dumps(obj) + "\n")
    server.stdin.flush()


def request(method, params=None):
    """A request has an id and expects a response with the same id."""
    global _next_id
    _next_id += 1
    send({"jsonrpc": "2.0", "id": _next_id, "method": method, "params": params or {}})
    while True:
        msg = json.loads(server.stdout.readline())
        if msg.get("id") == _next_id:
            print(f"\nSERVER -> CLIENT\n{json.dumps(msg, indent=2)[:1500]}")
            return msg


def notify(method, params=None):
    """A notification has NO id and gets no response."""
    send({"jsonrpc": "2.0", "method": method, **({"params": params} if params else {})})


print("STEP 1: handshake - client says who it is and which protocol version it speaks")
request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "raw-demo", "version": "0.1"}})
notify("notifications/initialized")

print("\n\nSTEP 2: discovery - what tools does this server offer?")
request("tools/list")

print("\n\nSTEP 3: execution - call a tool with JSON arguments")
request("tools/call", {"name": "add_note", "arguments": {"title": "demo", "text": "written via raw JSON-RPC"}})

print("\n\nSTEP 4: resources - read data exposed by the server")
request("resources/read", {"uri": "notes://all"})

server.stdin.close()
server.terminate()
print("\n\nDone. initialize -> initialized -> tools/list -> tools/call -> resources/read")
