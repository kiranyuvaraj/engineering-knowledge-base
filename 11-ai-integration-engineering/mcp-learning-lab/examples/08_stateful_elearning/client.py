"""simulate a complete 3-question quiz session for a student."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value

import random


async def main(student_id="S101", topic="Python decorators", n=3):
    random.seed(7)   # the simulated student answers at random
    async with Client(stdio(HERE / "elearning_server.py")) as c:
        call = lambda tool, args: c.call_tool(tool, args)
        sess = value(await call("start_session", {"student_id": student_id, "topic": topic}))
        sid = sess["session_id"]
        print("Session started:", sess, "\n")
        for _ in range(n):
            q = value(await call("ask_question", {"session_id": sid}))
            print(f"Q{q['question_number']}. {q['question']}")
            for k, v in q["options"].items():
                print(f"    {k}) {v}")
            choice = random.choice(list(q["options"]))
            fb = value(await call("submit_answer", {"session_id": sid, "answer": choice}))
            mark = "CORRECT" if fb["correct"] else f"WRONG (answer: {fb['correct_answer']})"
            print(f"  Student answered {choice} -> {mark} | score {fb['score']}/{fb['questions_asked']}")
            print(f"  Explanation: {fb['explanation']}\n")
        print("=== SESSION SUMMARY ===")
        for k, v in value(await call("end_session", {"session_id": sid})).items():
            print(f"{k:16s}: {v}")


asyncio.run(main())
