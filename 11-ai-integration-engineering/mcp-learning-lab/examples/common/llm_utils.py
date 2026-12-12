# Small LLM helper shared by the MCP servers (examples 07-09). Falls back to a template if no key / error.
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def llm_available() -> bool:
    return bool(os.getenv("GROQ_API_KEY"))


def ask_llm(prompt, system="You are a helpful assistant.", fallback=None, temperature=0.4):
    if not llm_available():
        return fallback if fallback is not None else "[LLM unavailable: set GROQ_API_KEY]"
    try:
        from groq import Groq
        client = Groq()
        r = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            temperature=temperature)
        return r.choices[0].message.content
    except Exception as e:
        return fallback if fallback is not None else f"[LLM error: {e}]"