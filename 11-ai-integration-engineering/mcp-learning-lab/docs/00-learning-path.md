# Learning path

Work through the repo in this order. Each step has a goal and a checkpoint question you should be
able to answer **without looking** before moving on.

| Step | Read | Run | Goal | Checkpoint |
|------|------|-----|------|------------|
| 1 | [01-concepts](01-concepts.md) | - | Understand why MCP exists and its vocabulary | What problem does MCP solve, and what are tools, resources and prompts? |
| 2 | [02-protocol-walkthrough](02-protocol-walkthrough.md) | `python tools/raw_protocol_demo.py` | See the real messages | Which message comes first, and why is `notifications/initialized` different from the others? |
| 3 | [03-assignment-walkthroughs](03-assignment-walkthroughs.md) #01 | `examples/01_calculator` | Write and test your first server | How does a Python function become a tool schema? |
| 4 | same, #02 to #04 | `examples/02_..` to `04_..` | Resources, prompts, progress, HTTP | When would you use a resource instead of a tool? |
| 5 | same, #05 | `examples/05_web_search_agent` | Let an LLM choose tools | What is the difference between calling a tool and an agent calling it? |
| 6 | same, #06 | `examples/06_fintech_auth_middleware` | Security in the server layer | Why is the API key hashed in the log? |
| 7 | same, #07, #08 | healthcare and e-learning | Tool chaining and state | Where does session state live, and when is it lost? |
| 8 | same, #09 | `examples/09_supply_chain_multi_agent` | Multi-agent design | Why does each agent only see some of the tools? |
| 9 | [04-theory-answers](04-theory-answers.md) | - | Consolidate the theory | Explain MCP to a non-technical person in 3 sentences |
| 10 | [05-interview-qa](05-interview-qa.md), [07-exercises](07-exercises.md) | `pytest` | Practise | Finish three exercises and write [my-notes](my-notes.md) |

Suggested pace: 6 to 8 hours total, split over a week.

## Setup once

```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest -q                                            # everything should pass
```

## Progress tracker

- [ ] Concepts read
- [ ] Raw protocol demo run and understood
- [ ] 01 calculator
- [ ] 02 primitives
- [ ] 03 progress and logging
- [ ] 04 HTTP transport
- [ ] 05 web search agent (needs Groq key)
- [ ] 06 auth middleware
- [ ] 07 healthcare pipeline
- [ ] 08 stateful session
- [ ] 09 multi-agent (needs Groq key)
- [ ] Three exercises from `07-exercises.md`
- [ ] `my-notes.md` filled in
