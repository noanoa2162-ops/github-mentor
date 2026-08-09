from __future__ import annotations

import json
import os
import re
from json import JSONDecodeError
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from langchain.tools import tool


_OWNER_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
_REPOSITORY_PATTERN = re.compile(r"^[A-Za-z0-9._-]+$")


def parse_repository(value: str) -> tuple[str, str]:
    """Normalize owner/repository input and reject malformed GitHub paths."""

    normalized = value.strip().rstrip("/")
    github_prefix = "https://github.com/"
    if normalized.lower().startswith(github_prefix):
        normalized = normalized[len(github_prefix) :]

    if normalized.endswith(".git"):
        normalized = normalized[:-4]

    parts = normalized.split("/")
    if len(parts) != 2:
        raise ValueError("Use a repository in owner/name form or a full github.com URL.")

    owner, repo = (part.strip() for part in parts)
    if not _OWNER_PATTERN.fullmatch(owner) or not _REPOSITORY_PATTERN.fullmatch(repo):
        raise ValueError("The GitHub owner or repository name contains unsupported characters.")

    return owner, repo


def normalize_issues(raw_issues: Any) -> list[dict[str, Any]]:
    """Map GitHub's mixed issues response to concise, model-ready issue records."""

    if not isinstance(raw_issues, list):
        raise ValueError("GitHub returned an unexpected issues response.")

    issues: list[dict[str, Any]] = []
    for issue in raw_issues:
        if not isinstance(issue, dict) or "pull_request" in issue:
            continue

        issues.append(
            {
                "number": issue.get("number"),
                "title": issue.get("title") or "Untitled issue",
                "body": (issue.get("body") or "")[:500],
                "labels": [
                    label.get("name")
                    for label in issue.get("labels", [])
                    if isinstance(label, dict) and label.get("name")
                ],
                "url": issue.get("html_url"),
            }
        )

    return issues


def fetch_open_issues(
    owner: str,
    repo: str,
    *,
    opener: Callable[..., Any] = urlopen,
    timeout: float = 10,
) -> dict[str, Any]:
    """Fetch one read-only page of open issues from GitHub's REST API."""

    owner, repo = parse_repository(f"{owner}/{repo}")
    url = (
        f"https://api.github.com/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/issues"
        "?state=open&per_page=30&sort=updated&direction=desc"
    )
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-mentor/0.1",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(url, headers=headers)
    try:
        with opener(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
            issues = normalize_issues(payload)
            return {"repository": f"{owner}/{repo}", "count": len(issues), "issues": issues}
    except HTTPError as error:
        return {
            "error": "GitHub API request failed",
            "status": error.code,
            "message": error.reason,
        }
    except (URLError, TimeoutError) as error:
        reason = getattr(error, "reason", error)
        return {"error": "GitHub API is unavailable", "message": str(reason)}
    except (JSONDecodeError, UnicodeDecodeError, ValueError) as error:
        return {"error": "GitHub returned an invalid response", "message": str(error)}


@tool
def list_open_issues(owner: str, repo: str) -> dict[str, Any]:
    """List recent open issues for one public GitHub repository. This tool is read-only.

    Args:
        owner: GitHub repository owner.
        repo: GitHub repository name.
    """

    return fetch_open_issues(owner, repo)
