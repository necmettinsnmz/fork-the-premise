"""Draw domain prompts, manage local cliché memory, rank options, and export reports."""

import argparse
from contextlib import closing
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import re
import sqlite3
import sys
import time

ASSETS = Path(__file__).resolve().parents[1] / "assets"
DOMAIN_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
AXES = ("utility", "originality", "verifiability")
MAX_LABELS = 24
DAY = 86_400


def cache_path():
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Caches"
    else:
        xdg = os.environ.get("XDG_CACHE_HOME")
        base = Path(xdg) if xdg and Path(xdg).is_absolute() else Path.home() / ".cache"
    return base / "fork-the-premise" / "banlist.sqlite3"


def load_pack(domain, directory):
    if not DOMAIN_NAME.fullmatch(domain):
        raise ValueError("Domain must use lowercase letters, digits, and single hyphens")
    pack = json.loads((directory / f"{domain}.json").read_text(encoding="utf-8"))
    if (not isinstance(pack, dict) or pack.get("version") != 1 or pack.get("id") != domain
            or any(not isinstance(pack.get(field), str) or not pack[field].strip()
                   for field in ("focus", "example_probe"))):
        raise ValueError("Domain pack must use version 1 with matching id, focus, and example_probe")
    for field in ("dimensions", "cards", "seeds", "mechanisms"):
        values = pack.get(field)
        if not isinstance(values, list) or not values or any(
            not isinstance(value, str) or not value.strip() for value in values
        ):
            raise ValueError(f"Domain pack requires a nonempty string list: {field}")
    if len(pack["dimensions"]) != 5 or len(set(pack["dimensions"])) != 5:
        raise ValueError("Domain pack requires five distinct dimensions")
    return pack


def draw(pack, cards, seed):
    if not isinstance(cards, list) or not cards or any(
        not isinstance(card, str) or not card.strip() for card in cards
    ):
        raise ValueError("Shared cards must be a nonempty array of strings")
    generator = random.Random(seed)
    return {
        "id": pack["id"],
        "focus": pack["focus"],
        "dimensions": pack["dimensions"],
        "example_probe": pack["example_probe"],
        "card": generator.choice(cards + pack["cards"]),
        "seed_word": generator.choice(pack["seeds"]),
        "mechanism": generator.choice(pack["mechanisms"]),
    }


def banlist(database, project, domain, mode, topic, labels=(), now=None):
    """Read the current scope or atomically merge labels with a 30-day lifetime."""
    timestamp = int(time.time()) if now is None else now
    key = json.dumps([os.path.normcase(str(project.resolve())), domain, mode, topic.casefold().strip()],
                     ensure_ascii=False)
    scope = hashlib.sha256(key.encode("utf-8")).hexdigest()
    labels = list(dict.fromkeys(" ".join(label.casefold().split()) for label in labels
                                if label.strip()))
    if any(len(label) > 100 for label in labels) or len(labels) > MAX_LABELS:
        raise ValueError("Provide at most 24 generic labels of up to 100 characters each")
    if labels:
        database.parent.mkdir(parents=True, exist_ok=True)
    elif not database.is_file():
        return []
    # A read opens the cache in SQLite read-only mode and does not create it.
    uri = f"{database.resolve().as_uri()}?mode={'rwc' if labels else 'ro'}"
    with closing(sqlite3.connect(uri, uri=True)) as connection, connection:
        if labels:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                "CREATE TABLE IF NOT EXISTS bans (scope TEXT, label TEXT, expires INTEGER,"
                " PRIMARY KEY (scope, label))"
            )
            connection.execute("DELETE FROM bans WHERE expires <= ?", (timestamp,))
            connection.executemany(
                "INSERT INTO bans VALUES (?, ?, ?) ON CONFLICT(scope, label)"
                " DO UPDATE SET expires = excluded.expires",
                [(scope, label, timestamp + 30 * DAY) for label in labels],
            )
            connection.execute(
                "DELETE FROM bans WHERE scope = ? AND label IN"
                " (SELECT label FROM bans WHERE scope = ? ORDER BY expires DESC, label LIMIT -1 OFFSET ?)",
                (scope, scope, MAX_LABELS),
            )
        elif not connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'bans'"
        ).fetchone():
            return []
        rows = connection.execute(
            "SELECT label FROM bans WHERE scope = ? AND expires > ? ORDER BY expires DESC, label",
            (scope, timestamp),
        )
        return [label for (label,) in rows]


def frontier(candidates):
    if not isinstance(candidates, list) or any(not isinstance(row, dict) for row in candidates):
        raise ValueError("Candidates must be an array of objects")
    ids = [row.get("id") for row in candidates]
    if any(not isinstance(name, str) or not name.strip() for name in ids) or len(set(ids)) != len(ids):
        raise ValueError("Candidate ids must be unique nonempty strings")
    scores = [tuple(row.get(axis) for axis in AXES) for row in candidates]
    if any(type(score) is not int or not 1 <= score <= 5 for score in itertools.chain.from_iterable(scores)):
        raise ValueError("All three scores must be integers from 1 to 5")
    return [
        row for row, score in zip(candidates, scores)
        if not any(other != score and all(a >= b for a, b in zip(other, score)) for other in scores)
    ]


def export(path, content, handoff):
    if handoff:
        content = "# Research handoff\n\n" + content
    if path is None:
        return content
    with path.open("x", encoding="utf-8", newline="\n") as file:
        file.write(content)
    return str(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    sample = commands.add_parser("draw")
    sample.add_argument("--domain", default="engineering")
    sample.add_argument("--domains-dir", type=Path, default=ASSETS / "domains")
    sample.add_argument("--seed", type=int)
    cache = commands.add_parser("banlist")
    cache.add_argument("--project", type=Path, default=Path.cwd())
    cache.add_argument("--domain", default="engineering")
    cache.add_argument("--mode", choices=("ideate", "challenge", "unblock"), required=True)
    cache.add_argument("--topic", required=True)
    cache.add_argument("--ban", nargs="+", default=[])
    commands.add_parser("pareto")
    output = commands.add_parser("export")
    output.add_argument("--save", type=Path)
    output.add_argument("--handoff", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "draw":
            pack = load_pack(args.domain, args.domains_dir)
            cards = json.loads((ASSETS / "cards/shared.json").read_text(encoding="utf-8"))
            result = draw(pack, cards, args.seed)
        elif args.command == "banlist":
            result = banlist(cache_path(), args.project, args.domain, args.mode, args.topic, args.ban)
        elif args.command == "pareto":
            result = frontier(json.load(sys.stdin.buffer))
        else:
            content = sys.stdin.buffer.read().decode("utf-8")
            if not content.strip():
                raise ValueError("Provide Markdown on standard input")
            result = export(args.save, content, args.handoff)
            if args.save is None:
                sys.stdout.buffer.write(result.encode("utf-8"))
                return
        sys.stdout.write(json.dumps(result, indent=2) + "\n")
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
