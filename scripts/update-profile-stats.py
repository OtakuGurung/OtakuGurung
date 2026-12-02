"""Refresh public GitHub totals in Sonia's crew dashboard."""

import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree


API = "https://api.github.com/users/OtakuGurung"
ASSET = Path(__file__).resolve().parents[1] / "assets/sonia-luffy-crew-id.svg"
SVG = "{http://www.w3.org/2000/svg}"
ElementTree.register_namespace("", SVG[1:-1])


def fetch(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "OtakuGurung-Profile-README"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def repositories():
    page = 1
    while True:
        batch = fetch(f"{API}/repos?per_page=100&page={page}")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def main():
    profile = fetch(API)
    repos = list(repositories())
    totals = {
        "repos": profile["public_repos"],
        "stars": sum(repo["stargazers_count"] for repo in repos),
        "forks": sum(repo["forks_count"] for repo in repos),
        "followers": profile["followers"],
    }
    source = ASSET.read_text(encoding="utf-8")
    root = ElementTree.fromstring(source)
    for node in root.iter(SVG + "text"):
        if key := node.get("data-stat"):
            step = int(node.get("data-step", 4))
            fraction = (0, .22, .50, .81, 1)[step]
            node.text = f"{round(totals[key] * fraction):,}"

    artwork_note = source.partition("<svg")[0]
    updated = artwork_note + ElementTree.tostring(root, encoding="unicode") + "\n"
    if updated != source:
        ASSET.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
