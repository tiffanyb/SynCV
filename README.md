# SynCV

## Features

- **Extract publications** from searchable CVs with Claude and save one JSON file per candidate.
- **Highlight PDFs** in blue for titles and gold for venues. Solid marks indicate first authorship or a top-tier venue. Outlines indicate other entries.
- **Export counts** to CSV for total, first-author, top-tier, security and journal publications.
- **Publish to Google Sheets** with one row per candidate, including venue counts, career history, funding and Google Scholar data.

[See two annotated CVs and try the offline example](example/README.md) · [Skip to the agent prompt](#agent-prompt)

## Manual setup and walkthrough

Start with [Mira Vale’s CV](example/pdf/mira_vale.pdf) and [Theo Finch’s CV](example/pdf/theo_finch.pdf). Use Bash on macOS or Linux and run the steps in one terminal. This walkthrough makes paid API calls.

### 1. Set up the project

Install Git and Python 3.10, then run the following commands.

```bash
git clone https://github.com/tiffanyb/SynCV.git
cd SynCV
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements-report.txt
```

Copy only the PDFs into a fresh directory so Claude processes both files from scratch.

```bash
RUN=$(mktemp -d "$PWD/../syncv-run.XXXXXXXX")
printf 'Keep this run path for later: %s\n' "$RUN"
mkdir "$RUN/pdf"
cp example/pdf/mira_vale.pdf example/pdf/theo_finch.pdf "$RUN/pdf/"
ls "$RUN/pdf"
```

### 2. Enter your API keys

[Anthropic](https://console.anthropic.com/settings/keys) extracts publications and counts venues. [OpenAI](https://platform.openai.com/api-keys) extracts career and funding details. Both receive CV text. These prompts hide your keys.

```bash
read -rsp 'Anthropic API key: ' ANTHROPIC_API_KEY
echo
read -rsp 'OpenAI API key: ' OPENAI_API_KEY
echo
export ANTHROPIC_API_KEY OPENAI_API_KEY
```

### 3. Extract publications

```bash
.venv/bin/python main.py extract "$RUN/pdf" "$RUN/json" --send-to-anthropic
```

Expect two `Created` messages. Check the titles, venues and author order in `$RUN/json` against the PDFs.

### 4. Highlight the CVs and export counts

```bash
.venv/bin/python main.py highlight "$RUN/pdf" "$RUN/json" "$RUN/highlighted"
.venv/bin/python counts.py "$RUN/json" "$RUN/counts.csv"
cat "$RUN/counts.csv"
```

Open the two PDFs in `$RUN/highlighted`. Compare the CSV with these reference counts. Review any differences, especially the model’s venue classifications.

| Candidate | Papers | First author | Top-tier | First author and top-tier |
|---|---:|---:|---:|---:|
| Mira Vale | 4 | 2 | 2 | 1 |
| Theo Finch | 3 | 1 | 1 | 1 |

### 5. Connect Google Sheets

1. [Enable the Sheets API](https://developers.google.com/workspace/guides/enable-apis) and [create a service account with a JSON key](https://developers.google.com/workspace/guides/create-credentials#service-account). Keep the key outside the repository.
2. [Create a private spreadsheet](https://sheets.new). Name the first tab **Review** and share the sheet with the service account’s `client_email` as **Editor**.
3. Copy the spreadsheet ID between `/d/` and `/edit` in its URL. Enter it and the key file path below.

```bash
read -rp 'Absolute path to service account JSON: ' GOOGLE_APPLICATION_CREDENTIALS
read -rp 'Spreadsheet ID: ' SYNCV_SHEET_ID
export GOOGLE_APPLICATION_CREDENTIALS SYNCV_SHEET_ID
export SYNCV_RANGE='Review!A:Z'
test -r "$GOOGLE_APPLICATION_CREDENTIALS" && echo 'Credential file is readable'
```

<details>
<summary>Copy the column headers into A1 before publishing</summary>

Paste the entire line into A1 on the Review tab. Check that Funding appears in Z1.

```text
Name	Email	Role	Start year	Years since start	Scholar URL	Citations	Check Scholar match	Papers	Top-tier	Top-tier security	Top-tier first author	Top-tier security first author	CCS	USENIX	NDSS	Oakland	Crypto	EuroCrypt	Other top-tier conferences	Other top-tier count	Other CSRankings conferences	Other CSRankings count	Top journals	Top journal count	Funding
```

</details>

### 6. Publish and verify

Run each command once. Before retrying, check column A and skip any candidate already listed.

```bash
.venv/bin/python report.py "$RUN/pdf/mira_vale.pdf" "$RUN/json" --allow-network --append
```

```bash
.venv/bin/python report.py "$RUN/pdf/theo_finch.pdf" "$RUN/json" --allow-network --append
```

Check for Mira and Theo in rows 2 and 3, with **4** and **3** papers in column I. The report searches Google Scholar by name. Disregard any matches for these fictional candidates.

```bash
unset ANTHROPIC_API_KEY OPENAI_API_KEY GOOGLE_APPLICATION_CREDENTIALS SYNCV_SHEET_ID SYNCV_RANGE
printf 'Local results: %s\n' "$RUN"
```

## Agent prompt

Open SynCV in your coding agent and paste the prompt below. It authorizes paid calls and writes to the designated demo sheet.

```text
Read README.md and AGENTS.md. Set up and run SynCV end to end for the
two fictional CVs in example/pdf. Create an isolated Python environment,
install dependencies and use a fresh output directory outside Git.

Use credentials from the environment. If any are missing, guide me
through configuring them privately. Never ask me to paste secrets into
chat. Help me connect a private demo spreadsheet and set up its Review
tab with the README headers. Confirm the destination if it is unclear.

I authorize paid Anthropic and OpenAI calls and Google Scholar searches
for these two CVs only. Extract publications from the original PDFs
without using the bundled JSON. Generate highlighted PDFs and counts.csv.
Check the results against the CVs and flag discrepancies.

I authorize adding headers to an empty Review tab and appending one
report per candidate to that demo tab only. Verify the headers, skip
existing names and never overwrite data. Read back the published rows.

Return links or paths to the JSON files, marked PDFs, CSV and sheet.
Summarize each candidate’s counts and report any incomplete steps.
```
