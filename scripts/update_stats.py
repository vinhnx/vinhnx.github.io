#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Refresh _data/stats.json with public GitHub and crates.io totals.

Set GITHUB_TOKEN to raise the GitHub rate limit. Any failed request or
implausible value aborts the run before the existing file is touched.
"""

import json
import os
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

USER = "vinhnx"
OUTPUT = Path(__file__).resolve().parent.parent / "_data" / "stats.json"
ATTEMPTS = 4
PAGE_SIZE = 100


def fetch(url: str, headers: dict[str, str] | None = None) -> Any:
    request = urllib.request.Request(
        url, headers={"User-Agent": "site-stats-updater", **(headers or {})}
    )
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            retryable = error.code == 429 or error.code >= 500
            if not retryable or attempt == ATTEMPTS:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == ATTEMPTS:
                raise
        time.sleep(2**attempt)
    raise AssertionError("unreachable")


def github(path: str) -> Any:
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    return fetch(f"https://api.github.com/{path}", headers)


def original_repos() -> dict[str, dict[str, Any]]:
    repos: dict[str, dict[str, Any]] = {}
    page = 1
    while True:
        batch = github(
            f"users/{USER}/repos?type=owner&sort=full_name&per_page={PAGE_SIZE}&page={page}"
        )
        repos.update({r["name"]: r for r in batch if not r["fork"] and not r["private"]})
        if len(batch) < PAGE_SIZE:
            return repos
        page += 1


def crate_downloads(name: str) -> int:
    return fetch(f"https://crates.io/api/v1/crates/{name}")["crate"]["downloads"]


def rounded(value: int) -> str:
    """Format a fast-moving count as a floor, for example 527425 as '527,000+'."""
    return f"{value // 1000 * 1000:,}+" if value >= 1000 else str(value)


def main() -> None:
    repos = original_repos()
    crates_user = fetch(f"https://crates.io/api/v1/users/{USER}")["user"]["id"]
    downloads = fetch(f"https://crates.io/api/v1/users/{crates_user}/stats")["total_downloads"]
    counts = {
        "stars": sum(r["stargazers_count"] for r in repos.values()),
        "repos": len(repos),
        "followers": github(f"users/{USER}")["followers"],
        "vtcode_stars": repos["VTCode"]["stargazers_count"],
        "vtcode_forks": repos["VTCode"]["forks_count"],
        "clendar_stars": repos["Clendar"]["stargazers_count"],
        "vtai_stars": repos["VT.ai"]["stargazers_count"],
    }
    crates = {
        "crate_downloads": downloads,
        "tui_shimmer_downloads": crate_downloads("tui-shimmer"),
    }
    if empty := [name for name, value in (counts | crates).items() if value <= 0]:
        raise SystemExit(f"Refusing to write implausible values for: {', '.join(empty)}")

    stats = {"updated": datetime.now(UTC).strftime("%b %Y")}
    stats |= {name: f"{value:,}" for name, value in counts.items()}
    stats |= {name: rounded(value) for name, value in crates.items()}
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(stats, indent=4) + "\n", encoding="utf-8")
    print(OUTPUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
