#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
publish_feed.py — публикация avito_feed.xml в docs/ через GitHub API.

Запускается в GitHub Actions после парсера. Не использует git, потому что
репозиторий создан в формате SHA-256, а стандартный checkout/actions с ним
не справляется. Токен берётся из GITHUB_TOKEN (его выдаёт сам workflow).

Что делает:
  1. читает avito_feed.xml из текущей папки;
  2. сравнивает с docs/avito_feed.xml в ветке;
  3. если файл изменился — создаёт blob/tree/commit и двигает ветку;
  4. если не изменился — ничего не коммитит.
"""

import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.github.com"


def api(method, url, token, payload=None):
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "avito-feed-publisher")
    if data is not None:
        req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            body = response.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        raise RuntimeError("%s %s -> HTTP %s: %s" % (method, url, exc.code, body)) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError("%s %s -> %s" % (method, url, exc.reason)) from exc


def get_file_sha(repo, path, ref, token):
    url = "%s/repos/%s/contents/%s?ref=%s" % (API, repo, path, ref)
    try:
        data = api("GET", url, token)
        return data.get("sha")
    except RuntimeError as exc:
        if "HTTP 404" in str(exc):
            return None
        raise


def create_blob(repo, content, token):
    data = api(
        "POST",
        "%s/repos/%s/git/blobs" % (API, repo),
        token,
        {
            "content": base64.b64encode(content).decode("ascii"),
            "encoding": "base64",
        },
    )
    return data["sha"]


def main():
    repo = os.environ.get("GITHUB_REPOSITORY")
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    token = os.environ.get("GITHUB_TOKEN")

    if not repo:
        raise SystemExit("Не задан GITHUB_REPOSITORY")
    if not token:
        raise SystemExit("Не задан GITHUB_TOKEN")

    feed_path = Path("avito_feed.xml")
    if not feed_path.exists():
        raise SystemExit("Не найден avito_feed.xml")
    feed = feed_path.read_bytes()
    if not feed.strip():
        raise SystemExit("avito_feed.xml пустой")

    ref = api("GET", "%s/repos/%s/git/ref/heads/%s" % (API, repo, branch), token)
    parent = ref["object"]["sha"]
    commit = api("GET", "%s/repos/%s/git/commits/%s" % (API, repo, parent), token)
    base_tree = commit["tree"]["sha"]

    old_feed_sha = get_file_sha(repo, "docs/avito_feed.xml", branch, token)
    new_feed_sha = create_blob(repo, feed, token)

    old_nojekyll_sha = get_file_sha(repo, "docs/.nojekyll", branch, token)
    nojekyll_sha = old_nojekyll_sha or create_blob(repo, b"", token)

    if old_feed_sha == new_feed_sha and old_nojekyll_sha:
        print("Фид не изменился, коммит не нужен.")
        return

    entries = [
        {
            "path": "docs/avito_feed.xml",
            "mode": "100644",
            "type": "blob",
            "sha": new_feed_sha,
        }
    ]
    if not old_nojekyll_sha:
        entries.append(
            {
                "path": "docs/.nojekyll",
                "mode": "100644",
                "type": "blob",
                "sha": nojekyll_sha,
            }
        )

    tree = api(
        "POST",
        "%s/repos/%s/git/trees" % (API, repo),
        token,
        {"base_tree": base_tree, "tree": entries},
    )
    new_commit = api(
        "POST",
        "%s/repos/%s/git/commits" % (API, repo),
        token,
        {
            "message": "Update Avito feed",
            "tree": tree["sha"],
            "parents": [parent],
        },
    )
    api(
        "PATCH",
        "%s/repos/%s/git/refs/heads/%s" % (API, repo, branch),
        token,
        {"sha": new_commit["sha"], "force": False},
    )
    print("Опубликовано: %s" % new_commit["sha"])


if __name__ == "__main__":
    main()
