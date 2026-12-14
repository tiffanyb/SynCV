# Two fictional CVs

Compare each source with its marked copy. These are synthetic records with hand-written publication flags. Real venue names illustrate the matching behavior. No model or spreadsheet account is needed.

| Candidate | Source | Publication data | Result | Papers | Top-tier | First author | Both |
|---|---|---|---|---:|---:|---:|---:|
| Mira Vale | [PDF](pdf/mira_vale.pdf) | [JSON](json/mira_vale.json) | [Marked PDF](highlighted/mira_vale_highlighted.pdf) | 4 | 2 | 2 | 1 |
| Theo Finch | [PDF](pdf/theo_finch.pdf) | [JSON](json/theo_finch.json) | [Marked PDF](highlighted/theo_finch_highlighted.pdf) | 3 | 1 | 1 | 1 |

[Open the spreadsheet-ready CSV](counts.csv). The columns overlap. Mira's NSDI paper counts toward both first-author and top-tier totals. Her USENIX Security paper counts toward top-tier and security totals, with a blue outline because she is listed second. The third paper has a solid blue title and a gold outline. The fourth has two outlines.

## Reproduce the results

After the [environment setup](../README.md#1-set-up-the-project), run these commands from the repository root with a fresh output directory.

```sh
.venv/bin/python main.py highlight example/pdf example/json demo-run
.venv/bin/python counts.py example/json demo-run/counts.csv
```

Expect eight marks for Mira and six for Theo. Download and open the PDFs locally if a browser preview hides annotations. Compare the CSV with the checked-in copy. The CSV contains one row per full JSON record. It omits the career, funding and Scholar fields available in the optional network report.

To experiment, copy the JSON directory, change a publication flag and regenerate both outputs in a new directory. The offline commands use the individual flags even when the cached summary fields are unchanged.
