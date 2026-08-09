# GitHub Mentor

A read-only LangChain agent that helps first-time open-source contributors choose one approachable issue from a public GitHub repository. It retrieves current issue metadata through the GitHub REST API, asks Gemini to evaluate scope and beginner signals, and returns a grounded recommendation with practical first steps.

Originally developed in April 2026. The LangChain integration, CLI, error handling, tests, CI, and portfolio documentation were hardened in August 2026.

## How it works

```text
owner/repository
       |
       v
validate repository input
       |
       v
GitHub REST API (read-only)
       |
       v
filter pull requests + trim issue context
       |
       v
Gemini tool-calling agent
       |
       v
one grounded recommendation + first steps
```

The system prompt requires the agent to use the tool result, avoid inventing issues or labels, include the issue URL when available, and report API errors or an empty result honestly.

## Run locally

Requirements: Python 3.11+, [uv](https://docs.astral.sh/uv/), and a Google AI API key.

```bash
copy .env.example .env
# Set GOOGLE_API_KEY in .env
uv sync --frozen
uv run python main.py freeCodeCamp/freeCodeCamp
```

A full GitHub URL is accepted as well:

```bash
uv run python main.py https://github.com/freeCodeCamp/freeCodeCamp
```

`GITHUB_TOKEN` is optional and is used only to increase the REST API rate limit for public issue reads. The application does not create issues, comments, branches, or pull requests.

## Tests

```bash
uv run python -m unittest discover -s tests -v
```

The suite covers repository validation, GitHub response normalization, pull-request filtering, request headers, token handling, agent input construction, and text extraction. CI installs from the lockfile, compiles the sources, and runs the tests without contacting Gemini or GitHub.

## Limitations

- The agent reviews the 30 most recently updated open issues, not the repository's complete backlog.
- Recommendation quality still depends on the clarity of issue metadata and model judgment.
- `gemini-3.1-pro-preview` is configurable through `GEMINI_MODEL` because preview model availability can change.
- Public issue text is sent to the configured Gemini model; do not use this tool for private or sensitive repositories.
