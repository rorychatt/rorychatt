#!/usr/bin/env python3
"""Check that each project appears in all public versions of the directory."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def main():
    projects = json.loads(read("scripts/projects.json"))
    urls = [p["url"] for p in projects]
    if len(set(urls)) != len(urls):
        raise SystemExit("Duplicate project URL in scripts/projects.json")

    data = json.loads(read("assets/data.js").split("=", 1)[1].strip().rstrip(";"))
    if [p["url"] for p in data["projects"]] != urls:
        raise SystemExit("Regenerate assets/data.js after changing the project list")

    cards = read("index.html").split("<!-- BEGIN projects -->")[1].split("<!-- END projects -->")[0]
    if re.findall(r'<h3><a href="([^"]+)"', cards) != urls:
        raise SystemExit("Run scripts/prerender.py to update the portfolio cards")

    for path in ("README.md", "llms.txt", "cv/index.html"):
        pattern = r'href="([^"]+)"' if path.endswith(".html") else r'\]\(([^)]+)\)'
        missing = set(urls) - set(re.findall(pattern, read(path)))
        if missing:
            raise SystemExit(f"{path} is missing {', '.join(sorted(missing))}")
    print(f"Verified {len(urls)} project links in the README, portfolio, llms.txt and CV")


if __name__ == "__main__":
    main()
