"""Summarize full SynCV JSON records locally, one row per file."""
import argparse
import csv
from pathlib import Path
from pydantic import ValidationError
from cv import CandidatePublication


def summarize(record):
    pubs = record.publications
    name = record.name.strip()
    if name.startswith(("=", "+", "-", "@")):
        name = "'" + name
    return [name, len(pubs), sum(p.is_top_tier_venue for p in pubs),
            sum(p.is_first_author for p in pubs),
            sum(p.is_first_author and p.is_top_tier_venue for p in pubs),
            sum(p.is_top_tier_security_conference for p in pubs),
            sum(p.is_first_author and p.is_top_tier_security_conference for p in pubs),
            sum(p.venue_type == "journal" and p.is_top_tier_venue for p in pubs)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path, help="New CSV file")
    args = parser.parse_args()
    files = sorted(f for f in args.cache.glob("*.json") if not f.name.startswith("."))
    if not files:
        parser.error("No JSON files found")
    rows = []
    for path in files:
        try:
            rows.append(summarize(CandidatePublication.model_validate_json(path.read_bytes())))
        except (OSError, ValidationError):
            parser.error(f"Expected readable full SynCV JSON in {path.name}")
    try:
        with args.output.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["Candidate", "Publications", "Top-tier", "First author",
                             "Top-tier first author", "Top-tier security",
                             "Top-tier security first author", "Top-tier journals"])
            writer.writerows(rows)
    except OSError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
