# SynCV

Start with [Mira Vale’s CV](example/pdf/mira_vale.pdf) and [Theo Finch’s CV](example/pdf/theo_finch.pdf). Extract publications with Claude, highlight both PDFs, check publication counts, and append one row per candidate to Google Sheets.

This walkthrough uses **only the two original PDFs** as input. It makes paid API calls. For a free run using prepared JSON, follow the [offline example](example/README.md). Coding agents should also read [AGENTS.md](AGENTS.md).

| Stage | Result | What leaves your computer |
|---|---|---|
| Extract | One JSON file per CV | Full CV text goes to Anthropic |
| Highlight and count | Two annotated PDFs and one CSV | Nothing |
| Generate the extended report | Career, funding, citation and venue fields | CV text goes to OpenAI, venue names to Anthropic and candidate names to Google Scholar |
| Publish | Two rows on a private Google Sheets tab | Google Sheets receives the report values. PDFs stay local. |

## Run with a coding agent

Open the repository in your coding agent. For a fully automated run, first configure the API keys and a private spreadsheet as described in steps 2 and 5. Launch the agent from that same shell so it inherits the environment variables. Paste this prompt only when you intend to authorize paid calls and a spreadsheet write.

```text
Read README.md and AGENTS.md, inspect the SynCV commands, and run the full
two-CV walkthrough. Execute it and verify the outputs.

Use only example/pdf/mira_vale.pdf and example/pdf/theo_finch.pdf as inputs.
Set up an isolated Python environment. Copy the two PDFs into a fresh private
run directory outside the repository. Start with an empty JSON directory.
Do not use the bundled JSON, marked PDFs or CSV as inputs.

I authorize the paid Anthropic and OpenAI calls and Google Scholar lookups
described in the README for these two fictional CVs only. Use credentials
from the environment. Never print secrets or ask me to paste keys into chat.
If configuration is missing, tell me which variables to set privately and
continue any independent steps. Do not substitute sample data for live calls.

Extract publications with Claude, inspect the JSON against each PDF, generate
highlighted copies and export counts.csv. Verify page counts and markings.
Compare the totals with the README and explain differences. Do not change
model output just to match the example.

I authorize appending one report per fictional candidate to the configured
private demo sheet only. Check SYNCV_SHEET_ID and SYNCV_RANGE, the 26 headers
and existing names before writing. Use the Google Sheets API to read the tab.
If the destination is unclear or the headers differ, pause the upload and
tell me what needs attention. Skip existing candidates. Never overwrite rows.
Run report.py for each missing candidate and read back the rows to verify
the names and counts. Treat Scholar matches for fictional people as unrelated.

Return links or paths to the two JSON files, highlighted PDFs, CSV and
spreadsheet, plus a table of candidate counts and upload status. Identify
any failed or skipped steps. Keep all generated data out of Git.
```

## 1. Set up the project

Use Bash on macOS or Linux with Git and Python 3.10. Run all blocks in the same terminal. Stop if any command fails. If you already cloned the project, start in its root and skip the first two lines.

```bash
git clone https://github.com/tiffanyb/SynCV.git
cd SynCV
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements-report.txt
```

Create a fresh run directory outside the checkout. SynCV skips existing JSON records, so using `example/json` would bypass Claude.

```bash
RUN=$(mktemp -d "$PWD/../syncv-run.XXXXXXXX")
printf 'Keep this run path for later: %s\n' "$RUN"
mkdir "$RUN/pdf"
cp example/pdf/mira_vale.pdf example/pdf/theo_finch.pdf "$RUN/pdf/"
ls "$RUN/pdf"
```

## 2. Supply your API keys

Use your own [Anthropic API key](https://console.anthropic.com/settings/keys) for extraction and venue counts and [OpenAI API key](https://platform.openai.com/api-keys) for career information. Both accounts need API access and available credit. If a secret manager already supplies these environment variables, skip this block.

```bash
read -rsp 'Anthropic API key: ' ANTHROPIC_API_KEY
echo
read -rsp 'OpenAI API key: ' OPENAI_API_KEY
echo
export ANTHROPIC_API_KEY OPENAI_API_KEY
```

The prompts hide your input. Keep secrets out of chat, source files and Git. SynCV reads the environment directly. It does not load a `.env` file. The defaults are `claude-sonnet-4-5` and `gpt-5`. If needed, set `ANTHROPIC_MODEL` or `OPENAI_MODEL` to a model your account supports for structured outputs.

## 3. Extract publications from both PDFs

```bash
.venv/bin/python main.py extract "$RUN/pdf" "$RUN/json" --send-to-anthropic
```

Look for two `Created` messages. Open `mira_vale.json` and `theo_finch.json` in the run’s JSON directory. Each publication includes its title, authors, venue and classification flags. Check that the titles match the printed text and that the first author is correct.

If you see `Using existing cache`, that file was reused. Retry failed extractions with the same run path to avoid paying again for successful files. To repeat extraction from scratch, create another fresh run in step 1.

## 4. Highlight and check the counts

```bash
.venv/bin/python main.py highlight "$RUN/pdf" "$RUN/json" "$RUN/highlighted"
.venv/bin/python counts.py "$RUN/json" "$RUN/counts.csv"
cat "$RUN/counts.csv"
```

Open `mira_vale_highlighted.pdf` and `theo_finch_highlighted.pdf` in the new highlighted folder. **Blue** marks titles and **gold** marks venues. A filled highlight means first author for a title or top-tier for a venue. An outline means the corresponding flag is false.

Compare the CSV with these hand-checked examples. The last column counts papers that meet both criteria.

| Candidate | Papers | First author | Top-tier | First author and top-tier |
|---|---:|---:|---:|---:|
| Mira Vale | 4 | 2 | 2 | 1 |
| Theo Finch | 3 | 1 | 1 | 1 |

Model classifications can vary. Check discrepancies against the PDFs. Text search can mark unrelated substrings or miss wrapped text, so count publication records, not annotations. The CSV recomputes counts from publication flags. The extended report reads cached totals. If you edit flags, update the corresponding totals and venue list in the JSON before publishing. Use fresh output paths to regenerate PDFs and CSV.

## 5. Prepare a private Google Sheet

1. In a Google Cloud project, [enable the Google Sheets API](https://developers.google.com/workspace/guides/enable-apis).
2. [Create a service account and a JSON key](https://developers.google.com/workspace/guides/create-credentials#service-account) if your organization permits it. Store the file outside this repository. You will need its absolute path and the service account’s `client_email`.
3. [Create a blank spreadsheet](https://sheets.new), rename its first tab to **Review**, and share the spreadsheet with the service account’s email as **Editor**. Keep general access restricted.
4. Copy the spreadsheet ID from the URL between `/d/` and `/edit`. The tab’s numeric `gid` is a different identifier.
5. Paste the tab-separated header below into **A1**. Check that **Funding** lands in **Z1**. The script appends data rows only.

```text
Name	Email	Role	Start year	Years since start	Scholar URL	Citations	Check Scholar match	Papers	Top-tier	Top-tier security	Top-tier first author	Top-tier security first author	CCS	USENIX	NDSS	Oakland	Crypto	EuroCrypt	Other top-tier conferences	Other top-tier count	Other CSRankings conferences	Other CSRankings count	Top journals	Top journal count	Funding
```

Enter the path as plain text without surrounding quotes.

```bash
read -rp 'Absolute path to service account JSON: ' GOOGLE_APPLICATION_CREDENTIALS
read -rp 'Spreadsheet ID: ' SYNCV_SHEET_ID
export GOOGLE_APPLICATION_CREDENTIALS SYNCV_SHEET_ID
export SYNCV_RANGE='Review!A:Z'
test -r "$GOOGLE_APPLICATION_CREDENTIALS" && echo 'Credential file is readable'
```

If the confirmation is missing, correct the path before continuing.

## 6. Publish the two rows

Check the destination first. Each command generates the full report and [appends one row](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets.values/append). Run the first command, verify Mira in row 2, then run the second.

```bash
.venv/bin/python report.py "$RUN/pdf/mira_vale.pdf" "$RUN/json" --allow-network --append
```

```bash
.venv/bin/python report.py "$RUN/pdf/theo_finch.pdf" "$RUN/json" --allow-network --append
```

**Verify the result.** Expect Mira Vale and Theo Finch in A2 and A3, with 4 and 3 papers in I2 and I3. Compare columns J through M with the reviewed JSON. Both candidates are fictional, so disregard any Scholar profile or citation count a name search returns. A missing-profile warning is normal here.

- **Avoid duplicates.** Check column A before retrying. Re-run only the missing candidate. The append operation does not deduplicate.
- **Preview without writing.** Omit `--append` to print a report locally. This still makes paid calls, and publishing repeats them.
- **If access fails**, check the API is enabled, the service account has Editor access, and the tab is named Review.
- **If Scholar is unavailable or service account keys are restricted**, import the generated `counts.csv` into a separate tab using **File → Import → Upload**. This gives the eight-column publication summary without the extended report fields.

## 7. Finish

```bash
unset ANTHROPIC_API_KEY OPENAI_API_KEY GOOGLE_APPLICATION_CREDENTIALS SYNCV_SHEET_ID SYNCV_RANGE
printf 'Local results: %s\n' "$RUN"
```

The files remain in the run directory. Keep the service account file private. Before using real CVs, confirm permission to send the data to each provider and review all inferred fields against the source materials.
