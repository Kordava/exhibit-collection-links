"""Build and open saved exhibit collection paths."""
import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlencode, urlsplit

PREFIX = "/collections/"


def build(section, topics):
    """Encode the section and every selected topic in a relative collection URL."""
    query = urlencode([("topic", topic) for topic in topics])
    path = PREFIX + quote(section, safe="")
    return path + ("?" + query if query else "") + "#results"


def open_collection(link):
    """Decode a saved collection link without losing repeated query keys."""
    parts = urlsplit(link)
    if parts.scheme or parts.netloc or not parts.path.startswith(PREFIX):
        raise ValueError("expected a local collection URL")
    segment = parts.path.removeprefix(PREFIX)
    if not segment or "/" in segment:
        raise ValueError("expected one encoded section")
    query = parse_qs(parts.query, keep_blank_values=True, strict_parsing=True)
    return {"section": unquote(segment, errors="strict"), "topics": query.get("topic", []),
            "anchor": unquote(parts.fragment, errors="strict")}


def entries(catalog, selection):
    """Open the selected section and return exhibits matching any selected topic."""
    sections = json.loads(catalog.read_text(encoding="utf-8"))
    section = selection["section"]
    if section not in sections:
        raise ValueError(f"unknown collection: {section}")
    topics = set(selection["topics"])
    return [exhibit["title"] for exhibit in sections[section]
            if not topics or topics.intersection(exhibit["topics"])]


def main():
    """Print a collection URL or reopen its section and filters."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    make = commands.add_parser("build")
    make.add_argument("section")
    make.add_argument("topics", nargs="*")
    reopen = commands.add_parser("open")
    reopen.add_argument("url")
    reopen.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "build":
            if not args.section:
                raise ValueError("section is required")
            print(build(args.section, args.topics))
        else:
            selection = open_collection(args.url)
            if args.catalog is not None:
                selection["exhibits"] = entries(args.catalog, selection)
            print(json.dumps(selection, ensure_ascii=False))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"{error}\n")
    return 0
