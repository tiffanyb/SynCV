# SynCV

Mark publication titles and venues on copies of academic CVs. Start with a folder of searchable PDFs. Each PDF pairs with a JSON file containing publication text and flags. You can supply that JSON yourself, reuse a previous SynCV cache, or request extraction from Claude.

**Running an agent?** Give it [AGENTS.md](AGENTS.md) and the paths to your private data. The demo needs no API key.

## Try a fictional CV

Use Python 3.10 (tested) in a dedicated virtual environment. From a macOS or Linux shell run

```sh
git clone https://github.com/tiffanyb/SynCV.git
cd SynCV
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python test_syncv.py demo demo
```

Open `demo/out/sample_highlighted.pdf`. The first title and venue have solid highlights. The second pair have outlines. The test deliberately submits one invalid record, so expect a ValidationError message followed by OK. For another demo use a fresh destination.

| Text | Solid highlight | Rectangle |
|---|---|---|
| Blue title | Candidate listed first | Other author position |
| Gold venue | Marked top-tier | Other venue |

## Process your own PDFs offline

Keep records outside this checkout. Give each CV a unique filename. The following example uses a private directory next to the repository.

```text
private/
  pdf/
    example.pdf
  json/
    example.json
  out/                      created on demand
    example_highlighted.pdf
```

The minimum contents of `example.json` are illustrated below. Match the actual printed wording, including punctuation. Use JSON booleans.

```json
{
  "publications": [
    {
      "title": "Measuring Example Clouds",
      "venue": "Example Systems Conference",
      "is_first_author": true,
      "is_top_tier_venue": false
    }
  ]
}
```

Run one file first, then the whole folder. Both commands work offline after installation.

```sh
.venv/bin/python main.py highlight ../private/pdf/example.pdf ../private/json ../private/out
.venv/bin/python main.py highlight ../private/pdf ../private/json ../private/out
```

Only direct PDF children are processed. Existing output paths are skipped. Use a fresh output folder after editing JSON. Keep source, cache and output directories separate. Cache identity depends on the filename alone, so use a new cache directory when replacing a CV.

## Optional extraction with Claude

This sends **full extracted CV text** to Anthropic and can incur charges. Use only with permission to share the data. Supply `ANTHROPIC_API_KEY` via your environment or secret manager. The default model is `claude-sonnet-4-5`. Set `ANTHROPIC_MODEL` to a compatible structured-output model if needed.

```sh
.venv/bin/python -m pip install -r requirements-extract.txt
.venv/bin/python main.py extract ../private/pdf/example.pdf ../private/json --send-to-anthropic
# Review the resulting JSON before processing the rest.
.venv/bin/python main.py extract ../private/pdf ../private/json --send-to-anthropic
.venv/bin/python main.py highlight ../private/pdf ../private/json ../private/out
```

Existing valid caches are reused. The full schema lives in `cv.py` under `CandidatePublication`. The extractor includes a static venue list from `csranking.py` for the separate CSRankings field. Gold uses the top-tier flag. Review model judgments and authorship against the source before relying on them. The tool does not establish publication quality or make hiring decisions.

## Verify results and recover from errors

- Exit 0 means the CLI finished, including any skips. Exit 1 indicates per-file failures. Exit 2 means an argument or setup problem. Logs may contain filenames. Keep them private.
- Missing JSON or ValidationError means you should check the stem, JSON syntax, required fields and boolean types. A truncated API response may require a smaller document or manual JSON.
- For a scanned document, create a searchable copy with approved local OCR first. For encrypted or damaged PDFs, supply an accessible copy.
- Each unique venue is searched across all pages. Its first flag wins. Titles are marked on the first matching page. Short names may match unrelated text. Line breaks, ligatures and spelling differences can cause misses. Check a sample visually. The annotation count includes existing highlights and rectangles and can exceed the number of publications.
- For SDK errors, check credentials, account access, model availability and structured-output support. Avoid retrying an entire batch until one file succeeds.

## Optional legacy spreadsheet report

This separate path requires a full extraction cache. It sends CV text to OpenAI, a name to Google Scholar and venue strings to Anthropic. Set `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` privately. `OPENAI_MODEL` defaults to `gpt-5`. Preview one row locally with

```sh
.venv/bin/python -m pip install -r requirements-report.txt
.venv/bin/python report.py ../private/pdf/example.pdf ../private/json --allow-network
```

Check the Scholar identity and all inferred values. The row order in `CV.synthesize` is contact, career, Scholar, publication totals, security and crypto counts, other venue lists and counts, then funding. To append one row, share the destination sheet with your service account as editor, set `GOOGLE_APPLICATION_CREDENTIALS` to its private JSON path, `SYNCV_SHEET_ID` to the spreadsheet ID and `SYNCV_RANGE` to a range such as `Review!A:Z`. Add `--append` to the report command only after verifying the destination. Each invocation repeats external calls and can append a duplicate. Live services are outside the offline test suite.
