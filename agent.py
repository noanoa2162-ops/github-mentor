from __future__ import annotations

import os
from typing import Any

from langchain.agents import create_agent

from tools import list_open_issues, parse_repository


DEFAULT_MODEL = "gemini-3.1-pro-preview"

SYSTEM_PROMPT = """You are GitHub Mentor, an AI assistant for first-time open-source contributors.

When the user provides a GitHub repository:
1. Call list_open_issues for that owner and repository.
2. Review only the issue data returned by the tool.
3. Choose one beginner-friendly issue. Prefer labels such as "good first issue",
   "beginner", "documentation", or "help wanted", and favor a clear, bounded scope.
4. Explain what the issue is about, why it is approachable, and give 2-3 concrete
   first steps. Include the issue URL when it is available.

Never invent an issue, label, URL, or repository detail. If the API returns no suitable
issues or an error, say so clearly. The tool is read-only; do not claim to edit GitHub.
"""


def build_agent(model_name: str | None = None):
    """Build the LangChain agent without making an API request."""

    selected_model = (model_name or os.getenv("GEMINI_MODEL") or DEFAULT_MODEL).strip()
    return create_agent(
        model=f"google_genai:{selected_model}",
        tools=[list_open_issues],
        system_prompt=SYSTEM_PROMPT,
    )


def run_agent(repository: str, agent: Any | None = None) -> str:
    """Recommend one beginner-friendly issue from an owner/repository input."""

    owner, repo = parse_repository(repository)
    runner = agent or build_agent()
    result = runner.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"Find one beginner-friendly issue in {owner}/{repo}.",
                }
            ]
        }
    )
    return extract_final_text(result)


def extract_final_text(result: dict[str, Any]) -> str:
    """Extract readable text from a LangChain agent result."""

    messages = result.get("messages") or []
    if not messages:
        raise RuntimeError("The agent returned no messages.")

    content = getattr(messages[-1], "content", None)
    if isinstance(content, str) and content.strip():
        return content.strip()

    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
                continue

            text = block.get("text") if isinstance(block, dict) else getattr(block, "text", None)
            if text:
                parts.append(str(text))

        combined = "\n".join(part.strip() for part in parts if part.strip())
        if combined:
            return combined

    raise RuntimeError("The agent returned no readable recommendation.")
