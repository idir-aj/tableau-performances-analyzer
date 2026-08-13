# WIP - Tableau Performance Analyzer

This project helps analyze Tableau workbook performance using:
- a workbook in `.twb` format
- a `perf_gantt.tab` file generated from Tableau Performance Recording

## Prerequisites

- Python installed and available in your terminal
- The following files in the [logs](logs) folder:
  - your Tableau workbook in `.twb` format
  - the `perf_gantt.tab` file

## 1) Retrieve the perf_gantt.tab file from Tableau

1. Open your workbook in Tableau Desktop.
2. Start Performance Recording (Help > Settings and Performance > Start Performance Recording).
3. Reproduce the slow action you want to analyze.
4. Stop Performance Recording (Help > Settings and Performance > Stop Performance Recording).
5. Tableau opens a performance workbook. Save this result as `.twbx`.
6. Rename the file extension from `.twbx` to `.zip`.
7. Open the ZIP archive and retrieve `perf_gantt.tab` from:
   - `Data/Documents/perf_gantt.tab`
8. Copy this file into the [logs](logs) folder.

## 2) Place the Tableau workbook to analyze

- Export or save the target workbook in `.twb` format.
- Place this `.twb` file in the [logs](logs) folder.

Example:
- [logs/Workbook.twb](logs/Workbook.twb)
- [logs/perf_gantt.tab](logs/perf_gantt.tab)

## 3) Run the analysis

From the project root, run:

```bash
python analyzer.py logs/perf_gantt.tab logs/Workbook.twb
```

Update the `.twb` filename to match your workbook.

## 4) Output

The script generates a JSON report here:
- [logs/report.json](logs/report.json)

You can then open this file and request a full performance diagnosis.

## 5) Useful prompt examples

Once [logs/report.json](logs/report.json) is generated, you can use prompts such as:

- Analyze report.json and give me a complete diagnosis.
- Give me an express health check with alert thresholds and statuses.
- Identify the top 3 bottlenecks and the slowest worksheets.
- Give me a prioritized action plan (impact / effort) to optimize this dashboard.
- List heavy calculations (INCLUDE, EXCLUDE, FIXED, RANK, STR) and propose rewrites.

## 6) Analysis framework used

The diagnosis is aligned with the rules defined in:
- [.github/copilot-instructions.md](.github/copilot-instructions.md)

In particular, the analysis follows:
- cross-checking performance_logs and workbook_metadata,
- evaluation against Tableau performance pillars,
- recommendation prioritization into quick wins, structural optimizations, and data architecture actions.
