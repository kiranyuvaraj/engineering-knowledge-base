# Interview questions and model answers

Practise answering out loud in 30 to 60 seconds. Replace the examples with your own experience.

### Fundamentals

**What is MCP in one sentence?**
A standard protocol that lets AI applications discover and call tools, read resources and use prompts from
servers, so integrations are built once and reused across models.

**How is MCP different from function calling?**
Function calling is how a *model* expresses "call this function". MCP is how an *application* finds and
executes those functions through a standard server interface. They work together: the client turns MCP tool
schemas into the model's function-calling format.

**How is MCP different from a REST API?**
REST is a general API style with no standard way for an AI to discover capabilities. MCP adds discovery
(`tools/list`), typed schemas, a session lifecycle and AI-oriented primitives on top, and often wraps REST APIs.

**Tool vs resource vs prompt?**
Tool: an action the model decides to call. Resource: read-only data by URI that the application supplies as
context. Prompt: a user-selected template.

**stdio vs HTTP transport?**
stdio: client launches a local subprocess, simplest, one client. HTTP: independent server, many remote clients,
needs real authentication.

### Design

**How do you write a good tool?**
One clear job, a precise description, typed parameters, helpful error messages that say what to do next,
bounded output size, idempotent where possible.

**How would you secure an MCP server?**
Authenticate (API key or OAuth), authorise per tool and role, validate inputs, rate limit, log with secrets
hashed, require human confirmation for destructive actions, and treat tool output as untrusted.
*Example 06 shows the decorator approach.*

**What is prompt injection in this context?**
Malicious instructions hidden in data a tool returns (a web page, an email) that try to steer the model. Mitigate
with least-privilege tools, output filtering, confirmations for sensitive actions and not mixing untrusted
content with privileged tools.

**How do you handle errors?**
Raise or return structured errors with actionable messages. Distinguish protocol errors from tool errors and
let the agent retry with corrected input.

**How would you manage state?**
In-memory per connection for demos (example 08); for production persist sessions in a database or cache keyed
by a session id.

**Why limit which tools an agent can see?**
Least privilege, fewer wrong choices, smaller prompts. Example 09 uses `include_tools`.

### Agents and scale

**What is an agent?**
An LLM in a loop that plans, calls tools, observes results and repeats until the task is done.

**How would you test an MCP server?**
Unit-test the business logic and call tools through an in-memory MCP client (see `tests/`). Disable the LLM in
tests so results are deterministic. Evaluate tool *selection* separately with a set of prompts.

**How would you scale it?**
Run HTTP servers statelessly behind a load balancer, move state to a database or cache, add timeouts, retries and
rate limits, and monitor latency, errors and token cost per tool.

**How do you keep LLM cost under control?**
Return compact results, cap output size, cache repeated calls, route simple tasks to smaller models, track cost
per request.

**What are the limits of MCP?**
It standardises connectivity, not reasoning or safety. You still need evaluation, guardrails and good tool design.

### About your project

**Walk me through one example end to end.**
Pick example 09 or 06. Say: goal, architecture, one design decision, one thing that failed or surprised you,
how you tested it, what you would improve.

**What would you change for production?**
Real data sources, OAuth instead of demo keys, persistent state, retries and timeouts around LLM calls,
observability, and an evaluation set for tool selection.
