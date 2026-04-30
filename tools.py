import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from langchain.tools import tool


@tool
def list_open_issues(owner: str, repo: str) -> dict:
    """Get a list of open issues for a GitHub repository to help find a task.

    Args:
        owner: Owner of the repo
        repo: Name of the repo
    """
    owner = quote(owner.strip(), safe="")
    repo_name = quote(repo.strip(), safe="")
    # bring a limited page of open issues
    url = f"https://api.github.com/repos/{owner}/{repo_name}/issues?state=open&per_page=15"

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-mentor",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=10) as response:
            raw_issues = json.loads(response.read().decode("utf-8"))

            mapped_issues = []
            for issue in raw_issues:
                # The GitHub issues endpoint also returns PRs under issues — skip them
                if "pull_request" not in issue:
                    mapped_issues.append({
                        "number": issue.get("number"),
                        "title": issue.get("title"),
                        # Truncate body to avoid sending huge text to the model
                        "body": issue.get("body", "")[:300] if issue.get("body") else "",
                        "labels": [label.get("name") for label in issue.get("labels", [])],
                    })
            return {"issues": mapped_issues}

    except HTTPError as error:
        return {
            "error": error.reason,
            "status": error.code,
            "message": error.read().decode("utf-8", errors="replace"),
        }
    except URLError as error:
        return {"error": str(error.reason)}