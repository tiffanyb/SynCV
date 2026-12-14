"""SynCV CLI. No network calls unless extract is explicitly requested."""
import argparse
from pathlib import Path
import sys

from pydantic import BaseModel, StrictBool
from cv import CV

COLORS = {
    "yellow": {"stroke": (0.99, 0.75, 0.18)},
    "blue": {"stroke": (0.37, 0.58, 0.92)},
}


class Entry(BaseModel):
    title: str
    venue: str
    is_first_author: StrictBool
    is_top_tier_venue: StrictBool


class Cache(BaseModel):
    publications: list[Entry]


def run(args):
    src = args.source
    files = sorted(f for f in src.iterdir() if f.is_file() and f.suffix.lower() == ".pdf"
                   and not f.name.startswith(".")) if src.is_dir() else [src]
    if not files or any(not f.is_file() or f.suffix.lower() != ".pdf" for f in files):
        raise ValueError("Expected a PDF or directory containing PDFs")
    if len({f.stem.casefold() for f in files}) != len(files):
        raise ValueError("Duplicate PDF stems. Rename them before running.")
    if any(f.parent.resolve() == args.output.resolve() for f in files):
        raise ValueError("Use a separate output directory")
    args.output.mkdir(parents=True, exist_ok=True)
    errors = 0
    for pdf in files:
        cache = args.cache / (pdf.stem + ".json")
        try:
            if args.action == "extract":
                if cache.exists():
                    Cache.model_validate_json(cache.read_bytes())
                    print("Using existing cache", cache)
                    continue
                cv = CV(str(pdf))
                cv.extract_publication()
                with cache.open("x", encoding="utf-8") as handle:
                    handle.write(cv.candidate.model_dump_json(indent=2))
                print("Created", cache)
            else:
                target = args.output / (pdf.stem + "_highlighted.pdf")
                if target.exists():
                    print("Skipping existing output", target)
                    continue
                cv = CV(str(pdf))
                if not cv.text.strip():
                    raise ValueError("No selectable text")
                cv.candidate = Cache.model_validate_json(cache.read_bytes())
                cv.highlight(str(args.output), COLORS)
        except Exception as exc:
            # SDK and validation messages may contain private document text.
            print(f"{pdf.name}: {type(exc).__name__}", file=sys.stderr)
            errors += 1
    return int(errors > 0)


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("highlight", "extract"):
        sub = actions.add_parser(action)
        sub.add_argument("source", type=Path, help="PDF or flat PDF directory")
        sub.add_argument("cache", type=Path, help="JSON directory")
        if action == "highlight":
            sub.add_argument("output", type=Path, help="separate PDF output directory")
        else:
            sub.add_argument("--send-to-anthropic", action="store_true", required=True,
                             help="Authorize sending full PDF text for paid extraction")
    args = parser.parse_args()
    if args.action == "extract":
        args.output = args.cache
    try:
        return run(args)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(cli())
