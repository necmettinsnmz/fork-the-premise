"""Look for related public work using a single authorized search query."""

import argparse
from http.client import HTTPException
import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

SOURCES = ("github", "hn", "arxiv")
MAX_RESPONSE_BYTES = 2_000_000
TIMEOUT = 8


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url, params, accept):
    request = Request(
        f"{url}?{urlencode(params)}",
        headers={"User-Agent": "fork-the-premise/0.1", "Accept": accept},
    )
    with build_opener(NoRedirect()).open(request, timeout=TIMEOUT) as response:
        payload = response.read(MAX_RESPONSE_BYTES + 1)
    if len(payload) > MAX_RESPONSE_BYTES:
        raise ValueError("Response exceeds the size limit")
    return payload


def text(value, length):
    return " ".join(value.split())[:length] if isinstance(value, str) else ""


def item(title, url, summary=""):
    url = text(url, 700)
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None:
        return None
    return {"title": text(title, 180), "url": url, "summary": text(summary, 350)}


def github(query, limit):
    # The qualifier is supplied by the helper and restricts even authenticated searches.
    params = {"q": f"{query} is:public", "per_page": str(limit)}
    gh = shutil.which("gh")
    data = None
    if gh and (os.name != "nt" or Path(gh).suffix.lower() == ".exe"):
        try:
            result = subprocess.run(
                [gh, "api", "--hostname", "github.com", "--method", "GET",
                 "search/repositories", "-f", f"q={params['q']}", "-f", f"per_page={limit}"],
                capture_output=True, timeout=TIMEOUT, check=True,
                env={**os.environ, "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1"},
            )
            data = json.loads(result.stdout)
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        data = json.loads(fetch(
            "https://api.github.com/search/repositories", params, "application/vnd.github+json"
        ))
    results = [
        item(row.get("full_name"), row.get("html_url"), row.get("description"))
        for row in data["items"][:limit]
        if row.get("private") is False
    ]
    return results, bool(data.get("incomplete_results"))


def hacker_news(query, limit):
    data = json.loads(fetch(
        "https://hn.algolia.com/api/v1/search",
        {"query": query, "tags": "story", "hitsPerPage": limit},
        "application/json",
    ))
    results = [
        item(row.get("title"), f"https://news.ycombinator.com/item?id={row['objectID']}", row.get("story_text"))
        for row in data["hits"][:limit] if str(row.get("objectID", "")).isdigit()
    ]
    return results, False


def arxiv(query, limit):
    # Quote a literal phrase so a search term cannot introduce a provider expression.
    term = query.replace('"', " ")
    data = fetch(
        "https://export.arxiv.org/api/query",
        {"search_query": f'all:"{term}"', "max_results": limit},
        "application/atom+xml",
    )
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ValueError("Unexpected XML declaration")
    namespace = {"atom": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(data)
    if root.tag != "{http://www.w3.org/2005/Atom}feed":
        raise ValueError("Expected an Atom feed")
    results = []
    for row in root.findall("atom:entry", namespace)[:limit]:
        url = row.findtext("atom:id", "", namespace)
        if url.startswith("http://arxiv.org/abs/"):
            url = "https://" + url.removeprefix("http://")
        if urlsplit(url).path.startswith("/api/errors"):
            raise ValueError("arXiv rejected the query")
        results.append(item(row.findtext("atom:title", "", namespace), url,
                            row.findtext("atom:summary", "", namespace)))
    return results, False


def probe(source, query, limit):
    try:
        providers = {"github": github, "hn": hacker_news, "arxiv": arxiv}
        items, incomplete = providers[source](query, limit)
        items = [entry for entry in items if entry]
        return {"status": "partial" if incomplete else "ok" if items else "no_results", "items": items}
    except HTTPError as error:
        status = "rate_limited" if error.code == 429 or (
            error.code == 403 and error.headers.get("X-RateLimit-Remaining") == "0"
        ) else "unavailable"
        return {"status": status, "http_status": error.code, "items": []}
    except (HTTPException, OSError, ValueError, TypeError, KeyError, AttributeError, ET.ParseError):
        return {"status": "unavailable", "items": []}


def search(sources, limit, *, offline=False, public_query=None, approved_query=None, pending_query=None):
    if offline:
        return {source: {"status": "offline", "items": []} for source in sources}
    if pending_query is not None or (public_query is None and approved_query is None):
        return {source: {"status": "approval_required", "items": []} for source in sources}
    query = public_query if public_query is not None else approved_query
    if not query.strip() or len(query) > 150 or any(ord(char) < 32 for char in query):
        raise ValueError("Use a single-line query of 1–150 characters")
    with ThreadPoolExecutor(max_workers=len(sources)) as executor:
        tasks = {source: executor.submit(probe, source, query, limit) for source in sources}
        return {source: task.result() for source, task in tasks.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    query = parser.add_mutually_exclusive_group()
    query.add_argument("--public-query")
    query.add_argument("--approved-query", help="Exact query approved for the listed services")
    query.add_argument("--pending-query", help="Preview only, without issuing requests")
    parser.add_argument("--sources", nargs="+", choices=SOURCES)
    parser.add_argument("--limit", type=int, choices=range(1, 11), default=4)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if args.approved_query is not None and not args.sources and not args.offline:
        parser.error("--approved-query requires the explicitly approved --sources")
    sources = tuple(dict.fromkeys(args.sources or SOURCES))
    try:
        results = search(
            sources, args.limit, offline=args.offline, public_query=args.public_query,
            approved_query=args.approved_query, pending_query=args.pending_query,
        )
    except ValueError as error:
        parser.error(str(error))
    sys.stdout.write(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
