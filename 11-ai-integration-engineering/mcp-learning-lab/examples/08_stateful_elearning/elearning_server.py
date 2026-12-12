import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))   # shared helpers
import json, re, uuid
from fastmcp import FastMCP
from llm_utils import ask_llm, llm_available

mcp = FastMCP("EdTech-Session")

# Server-side session memory (lives as long as the server process / MCP connection)
SESSIONS: dict[str, dict] = {}

FALLBACK_Q = {
    "question": "Which statement best describes the purpose of a unit test? (offline fallback question)",
    "options": {"A": "To make the UI look better", "B": "To verify that a small piece of code behaves as expected",
               "C": "To deploy the application", "D": "To compress source code"},
    "correct": "B",
    "explanation": "Unit tests verify small units of code in isolation.",
}


def _extract_json(text: str):
    text = re.sub(r"```(?:json)?", "", text).strip()
    return json.loads(text[text.find("{"): text.rfind("}") + 1])


@mcp.tool
def start_session(student_id: str, topic: str) -> dict:
    """Initialise a learning session and store its state."""
    sid = uuid.uuid4().hex[:8]
    SESSIONS[sid] = {"student_id": student_id, "topic": topic, "score": 0,
                     "questions_asked": 0, "current": None, "history": []}
    return {"session_id": sid, "student_id": student_id, "topic": topic, "score": 0, "questions_asked": 0}


@mcp.tool
def ask_question(session_id: str) -> dict:
    """Generate a multiple-choice question on the session topic with an LLM and store it in the session."""
    s = SESSIONS.get(session_id)
    if not s:
        return {"error": "Invalid session_id"}
    prompt = (f"Create ONE multiple-choice question about '{s['topic']}' for a student. "
              f"Avoid repeating these earlier questions: {[h['question'] for h in s['history']]}. "
              'Reply with ONLY JSON: {"question": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, '
              '"correct": "A|B|C|D", "explanation": "..."}')
    q = None
    if llm_available():
        try:
            q = _extract_json(ask_llm(prompt, system="You are a quiz generator. Output valid JSON only.", temperature=0.8))
            assert q["correct"] in "ABCD" and set(q["options"]) == set("ABCD")
        except Exception:
            q = None
    q = q or FALLBACK_Q
    s["current"] = q
    s["questions_asked"] += 1
    # the correct answer stays on the server, the client only receives the question
    return {"session_id": session_id, "question_number": s["questions_asked"],
            "question": q["question"], "options": q["options"]}


@mcp.tool
def submit_answer(session_id: str, answer: str) -> dict:
    """Evaluate the answer for the current question, update score and return feedback."""
    s = SESSIONS.get(session_id)
    if not s:
        return {"error": "Invalid session_id"}
    q = s["current"]
    if not q:
        return {"error": "No active question. Call ask_question first."}
    correct = answer.strip().upper() == q["correct"]
    if correct:
        s["score"] += 1
    s["history"].append({"question": q["question"], "answer": answer.upper(), "correct": correct})
    s["current"] = None
    return {"correct": correct, "correct_answer": q["correct"], "explanation": q["explanation"],
            "score": s["score"], "questions_asked": s["questions_asked"]}


@mcp.tool
def end_session(session_id: str) -> dict:
    """Return a session summary with a personalised LLM-generated improvement tip."""
    s = SESSIONS.pop(session_id, None)
    if not s:
        return {"error": "Invalid session_id"}
    total = s["questions_asked"]
    pct = round(100 * s["score"] / total, 1) if total else 0.0
    fallback = ("Great work! Keep practising." if pct >= 80 else
                "Review the explanations of the questions you missed and try again.")
    tip = ask_llm(f"A student scored {s['score']}/{total} ({pct}%) in a quiz on '{s['topic']}'. "
                  f"Their answers: {s['history']}. Give ONE short, personalised improvement tip (max 40 words).",
                  system="You are an encouraging tutor.", fallback=fallback)
    return {"student_id": s["student_id"], "topic": s["topic"], "total_questions": total,
            "score": s["score"], "percentage": pct, "improvement_tip": tip.strip()}


if __name__ == "__main__":
    mcp.run()