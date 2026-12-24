"""Run one prompt version on the dataset and report the scores."""

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import TypedDict

from anthropic.types import MessageParam

from client.client import GRADER_MODEL, ClaudeClient
from dataset.dataset import DATASET_FILE
from graders.code_grader import CodeGrade, CodeGrader
from graders.model_grader import ModelGrade, ModelGrader
from prompts import PROMPTS, render
from schemas.schema import TestCase

RESULTS_DIR = Path(__file__).parent / "results"


class Result(TypedDict):
    """One ticket's output and grades."""

    test_case: TestCase
    output: str
    code_grade: CodeGrade
    model_grade: ModelGrade
    score: float


class Summary(TypedDict):
    """Averages over all tickets. Scores are out of 10, accuracies from 0 to 1."""

    code_score: float
    model_score: float
    score: float
    category_accuracy: float
    priority_accuracy: float


class Evaluator:
    def __init__(self, claude: ClaudeClient, model_grader: ModelGrader, version: str, split: str) -> None:
        self.claude = claude
        self.version = version
        self.split = split
        self.code_grader = CodeGrader()
        self.model_grader = model_grader

    def run(self) -> Summary:
        """Evaluate every ticket in the split, save the report and return the averages."""
        test_cases = self._load_test_cases()

        results: list[Result] = []
        for number, test_case in enumerate(test_cases, start=1):
            result = self._run_test_case(test_case)
            results.append(result)
            print(f"[{number}/{len(test_cases)}] {test_case['id']}: {result['score']:.1f}")

        summary = self._summarize(results)
        self._save_report(summary, results)
        return summary

    def _load_test_cases(self) -> list[TestCase]:
        dataset: list[TestCase] = json.loads(DATASET_FILE.read_text(encoding="utf-8"))
        test_cases = [test_case for test_case in dataset if test_case["split"] == self.split]
        if not test_cases:
            raise ValueError(f"No '{self.split}' tickets in {DATASET_FILE}")
        return test_cases

    def _run_test_case(self, test_case: TestCase) -> Result:
        # A new list for each ticket, so one ticket can't influence the next
        messages: list[MessageParam] = []
        self.claude.add_user_message(messages, render(self.version, test_case["ticket"]))
        output = self.claude.chat(messages)

        code_grade = self.code_grader.grade(test_case, output)
        model_grade = self.model_grader.grade(test_case, output)

        return {
            "test_case": test_case,
            "output": output,
            "code_grade": code_grade,
            "model_grade": model_grade,
            "score": mean([code_grade["score"], model_grade["score"]]),
        }

    @staticmethod
    def _summarize(results: list[Result]) -> Summary:
        # True counts as 1 and False as 0, so the mean of the checks is the accuracy
        return {
            "code_score": mean(r["code_grade"]["score"] for r in results),
            "model_score": mean(r["model_grade"]["score"] for r in results),
            "score": mean(r["score"] for r in results),
            "category_accuracy": mean(int(r["code_grade"]["category_correct"]) for r in results),
            "priority_accuracy": mean(int(r["code_grade"]["priority_correct"]) for r in results),
        }

    def _save_report(self, summary: Summary, results: list[Result]) -> None:
        """Save to results/{version}_{split}.json, replacing any earlier run."""
        RESULTS_DIR.mkdir(exist_ok=True)
        report_file = RESULTS_DIR / f"{self.version}_{self.split}.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump({"summary": summary, "results": results}, f, indent=2, ensure_ascii=False)
        print(f"\nSaved report to {report_file}")


def print_summary(version: str, split: str, summary: Summary) -> None:
    print(f"\n{version} on {split}")
    print(f"  Code score:        {summary['code_score']:.1f} / 10")
    print(f"  Model score:       {summary['model_score']:.1f} / 10")
    print(f"  Average:           {summary['score']:.1f} / 10")
    print(f"  Category accuracy: {summary['category_accuracy']:.0%}")
    print(f"  Priority accuracy: {summary['priority_accuracy']:.0%}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one prompt version on the dataset and report the scores.")
    parser.add_argument("--version", choices=sorted(PROMPTS), required=True)
    parser.add_argument("--split", choices=["dev", "holdout"], default="dev")
    args = parser.parse_args()

    # A stronger model grades, so Haiku isn't marking its own work
    model_grader = ModelGrader(ClaudeClient(model=GRADER_MODEL, max_tokens=8000))
    summary = Evaluator(ClaudeClient(), model_grader, args.version, args.split).run()
    print_summary(args.version, args.split, summary)


if __name__ == "__main__":
    main()
