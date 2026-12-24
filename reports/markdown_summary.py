"""Prints a saved evaluation as Markdown, for the GitHub Actions run summary."""
import argparse
import json
from pathlib import Path

from reports.html_report import summary_stats
from schemas.results import Result, Summary

RESULTS_DIR = Path(__file__).parent.parent / "results"


def render_markdown(version: str, summary: Summary, results: list[Result], report_url: str) -> str:
    rows = "\n".join(f"| {label} | {value} |" for label, value in summary_stats(summary, results).items())
    return f"""## Prompt evaluation: {version}

| Metric | Result |
|---|---|
{rows}

[Open the full HTML report]({report_url})
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Print a saved evaluation as Markdown.")
    parser.add_argument("--version", required=True)
    parser.add_argument("--report-url", required=True)
    args = parser.parse_args()

    report = json.loads((RESULTS_DIR / f"{args.version}.json").read_text(encoding="utf-8"))
    print(render_markdown(args.version, report["summary"], report["results"], args.report_url))


if __name__ == "__main__":
    main()
