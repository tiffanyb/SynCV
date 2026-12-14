# SynCV

Mark publication titles and venues on copies of academic CVs. Start with a folder of searchable PDFs. Each PDF pairs with a JSON file containing publication text and flags. You can supply that JSON yourself, reuse a previous SynCV cache, or request extraction from Claude.

**Running an agent?** Give it [AGENTS.md](AGENTS.md) and the paths to your private data. The demo needs no API key.

## Features

[See two fictional CVs before and after highlighting](example/) and [compare their publication counts](example/counts.csv).

| Task | How it works | Credentials |
|---|---|---|
| Highlight a PDF or folder | `main.py highlight` marks titles by authorship and venues by tier | None |
| Count publications | `counts.py` exports total, top-tier, first-author, joint, security and journal counts to CSV | None |
| Extract full JSON | `main.py extract` sends searchable CV text to Claude and caches the result | Anthropic |
| Preview the extended report | `report.py --allow-network` adds career, funding, Scholar, security and crypto venue information | OpenAI and Anthropic |
| Append a single candidate to Google Sheets | Add `--append` to the extended report after checking the sheet and row | Both API keys and a Google service account |

## API keys and privacy

Each user supplies their own credentials. The SDKs read `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` from the process environment. SynCV has no built-in keys and does not automatically load a .env file. Prefer a secret manager. For an interactive Bash session you can use a hidden prompt for Claude extraction.

```bash
read -rs -p 'Anthropic API key: ' ANTHROPIC_API_KEY
echo
export ANTHROPIC_API_KEY
# Run the authorized extraction in this shell, then clear the variable.
unset ANTHROPIC_API_KEY
```

For the extended report, supply both keys in the same shell while it runs. Keep Google credentials outside the checkout. Only the Sheets append step reads the service account file. Never put keys in prompts, command arguments, commits or shared logs. Generated JSON and CSV may contain personal data.

## Offline publication counts

After installation, run `.venv/bin/python counts.py example/json counts.csv` or replace the input path with a directory of full SynCV records. Open the new file in Excel or import it into Sheets. The command refuses to overwrite files. It recomputes totals from publication flags, independent of how many text matches appear in the PDF. The minimal highlighting schema lacks the fields needed for this export. Duplicate records are counted separately.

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
- Each unique venue is searched across all pages. Its first flag wins. Titles are marked on the first matching page. Short names may match unrelated text, e.g. CHI inside TEACHING. Line breaks, ligatures and spelling differences can cause misses. Check a sample visually. The annotation count includes existing highlights and rectangles and can exceed the number of publications.
- For SDK errors, check credentials, account access, model availability and structured-output support. Avoid retrying an entire batch until one file succeeds.

## Optional legacy spreadsheet report

This separate path requires a full extraction cache. It sends CV text to OpenAI, a name to Google Scholar and venue strings to Anthropic. Set `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` privately. `OPENAI_MODEL` defaults to `gpt-5`. Preview one row locally with

```sh
.venv/bin/python -m pip install -r requirements-report.txt
.venv/bin/python report.py ../private/pdf/example.pdf ../private/json --allow-network
```

Check the Scholar identity and all inferred values. The row order in `CV.synthesize` is contact, career, Scholar, publication totals, security and crypto counts, other venue lists and counts, then funding. To append one row, share the destination sheet with your service account as editor, set `GOOGLE_APPLICATION_CREDENTIALS` to its private JSON path, `SYNCV_SHEET_ID` to the spreadsheet ID and `SYNCV_RANGE` to a range such as `Review!A:Z`. Add `--append` to the report command only after verifying the destination. Each invocation repeats external calls and can append a duplicate. Live services are outside the offline test suite.
