"""
Exercise 1 - the three MCP primitives in one server:
  TOOLS     = actions the LLM can invoke          (model-controlled)
  RESOURCES = read-only data addressed by a URI   (application-controlled)
  PROMPTS   = reusable prompt templates           (user-controlled)
"""
from fastmcp import FastMCP

mcp = FastMCP("Notes")
NOTES: dict[str, str] = {"welcome": "Hello from MCP!", "todo": "Finish Assignment 10"}


# ---- TOOLS ----
@mcp.tool
def add_note(title: str, text: str) -> str:
    """Create or overwrite a note."""
    NOTES[title] = text
    return f"Saved note '{title}'"


@mcp.tool
def search_notes(keyword: str) -> list[str]:
    """Return titles of notes whose text contains the keyword."""
    return [t for t, x in NOTES.items() if keyword.lower() in x.lower()]


@mcp.tool
def delete_note(title: str) -> str:
    """Delete a note by title."""
    if title not in NOTES:
        raise ValueError(f"No note called '{title}'")
    del NOTES[title]
    return f"Deleted '{title}'"


# ---- RESOURCES ----
@mcp.resource("notes://all")
def all_notes() -> str:
    """Every note as text."""
    return "\n".join(f"{t}: {x}" for t, x in NOTES.items())


@mcp.resource("notes://{title}")          # resource TEMPLATE (parameterised URI)
def one_note(title: str) -> str:
    """A single note."""
    return NOTES.get(title, "(not found)")


# ---- PROMPTS ----
@mcp.prompt
def summarize_note(title: str) -> str:
    """Prompt template that asks an LLM to summarise one note."""
    return f"Summarise this note in one sentence:\n\n{NOTES.get(title, '(not found)')}"


if __name__ == "__main__":
    mcp.run()
