"""Publish public discussion metadata for the static CAREC site."""
import json
import subprocess
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "evaluation/discussions.json"
QUERY = """
query { repository(owner:"vinodkumar1947", name:"CAREC-Project") {
  pinnedDiscussions(first:5) { nodes { discussion { ...Post bodyText } } }
  discussions(first:12, orderBy:{field:UPDATED_AT, direction:DESC}) { nodes { ...Post } }
} }
fragment Post on Discussion { number title updatedAt category { name } comments { totalCount } }
"""


def post(node):
    return {"number": node["number"], "title": node["title"],
            "updatedAt": node["updatedAt"], "category": node["category"]["name"],
            "comments": node["comments"]["totalCount"]}


def feed(repository):
    pinned = []
    seen = set()
    for item in repository["pinnedDiscussions"]["nodes"]:
        node = item["discussion"]
        if not node or node["number"] in seen:
            continue
        seen.add(node["number"])
        intro = next((line.strip() for line in node["bodyText"].splitlines() if line.strip()), "")
        pinned.append(dict(post(node), preview=intro if len(intro) <= 240 else intro[:237] + "…"))
    pinned.sort(key=lambda p: p["number"] != 86)
    latest = []
    for node in repository["discussions"]["nodes"]:
        if node["number"] not in seen:
            seen.add(node["number"])
            latest.append(post(node))
            if len(latest) == 5:
                break
    return {"pinned": pinned, "latest": latest}


if __name__ == "__main__":
    response = json.loads(subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + QUERY]))
    if response.get("errors"):
        raise RuntimeError("GitHub returned incomplete discussion data")
    data = feed(response["data"]["repository"])
    OUTPUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
