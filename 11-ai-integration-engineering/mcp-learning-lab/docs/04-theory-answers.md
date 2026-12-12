# Theory notes (short answers)

Use these to check your own understanding. Write your own versions in [my-notes.md](my-notes.md).

**1. What is MCP and why is it important for agentic AI?**
An open JSON-RPC protocol that lets AI applications discover and use tools, resources and prompts from servers
in a standard way. Agents must act, not only write text, and MCP gives them one discoverable, reusable
action layer.

**2. Why do traditional integrations not scale?**
N x M custom connectors, vendor lock-in, tight coupling to the agent, no runtime discovery, inconsistent
security and auditing, duplicated work across teams.

**3. How does MCP improve tool selection?**
Every tool has a name, a description and a typed schema delivered at runtime, so the model chooses from
structured metadata. Clients can also filter which tools an agent sees.

**4. How does MCP reduce hallucination?**
It grounds answers in live data and moves exact work (maths, queries) into code. It does not remove
hallucination: the model can still misread or ignore tool output.

**5. Explain MCP with the USB-C analogy.**
One standard port instead of a cable per device. The agent is the laptop, servers are the peripherals.

**6. Describe the workflow of an MCP-enabled agent.**
Query, connect and initialize, `tools/list`, LLM selects a tool, `tools/call`, server executes, result back to the
LLM (repeat if needed), final answer.

**7. What is the role of an MCP server?**
Host and describe tools, resources and prompts; execute requests; wrap backends; enforce auth, validation,
rate limits and logging.

**8. How does MCP support interoperability across models?**
It standardises the client-server interface, not the model. The client converts schemas for each provider,
so one server works with many models and frameworks.

**9. What does extensibility mean here?**
New capabilities are added as new tools or servers and discovered automatically, with no change to agent code.

**10. Name a limitation of MCP.**
It does not guarantee correct reasoning, correct tool choice or security. Those need guardrails, evaluation
and access control.

**11. Give a real-world use case.**
A support agent using order, shipping, refund and knowledge-base servers to answer with live data and
central auditing.

**12. How does MCP help with real-time actions?**
The model decides, the client calls the tool, the server executes immediately and returns the result; progress
and logs can stream during long calls.
