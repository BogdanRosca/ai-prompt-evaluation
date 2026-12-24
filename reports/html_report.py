"""Builds an HTML page from the evaluation results."""
from html import escape
from pathlib import Path
from string import Template

from graders.code_grader import CodeGrade
from graders.model_grader import ModelGrade
from schemas.results import Result, Summary

TEMPLATE_FILE = Path(__file__).parent / "report_template.html"
PASS_SCORE = 7


class HtmlReport:
    def __init__(self, version: str, split: str, summary: Summary, results: list[Result]) -> None:
        self.version = version
        self.split = split
        self.summary = summary
        self.results = results

    def save(self, output_file: Path) -> None:
        output_file.write_text(self.render(), encoding="utf-8")

    def render(self) -> str:
        template = Template(TEMPLATE_FILE.read_text(encoding="utf-8"))
        return template.substitute(
            title=escape(f"Prompt Evaluation Report: {self.version} on {self.split}"),
            stats=self._render_stats(),
            rows="".join(self._render_row(result) for result in self.results),
        )

    def _render_stats(self) -> str:
        passed = sum(result["score"] >= PASS_SCORE for result in self.results)
        stats = {
            "Test cases": str(len(self.results)),
            "Average score": f"{self.summary['score']:.1f} / 10",
            f"Pass rate (≥{PASS_SCORE})": f"{passed / len(self.results):.0%}",
            "Code score": f"{self.summary['code_score']:.1f} / 10",
            "Model score": f"{self.summary['model_score']:.1f} / 10",
            "Category accuracy": f"{self.summary['category_accuracy']:.0%}",
            "Priority accuracy": f"{self.summary['priority_accuracy']:.0%}",
        }
        return "".join(
            f'<div class="stat-box"><div>{label}</div><div class="stat-value">{value}</div></div>'
            for label, value in stats.items()
        )

    def _render_row(self, result: Result) -> str:
        # Escape everything written by Claude, or HTML in an answer would break the page
        test_case = result["test_case"]
        return f"""
            <tr>
                <td><p><strong>{escape(test_case["id"])}</strong></p>{escape(test_case["ticket"])}</td>
                <td>
                    <p><strong>Category:</strong> {escape(test_case["expected_category"])}<br>
                    <strong>Priority:</strong> {escape(test_case["expected_priority"])}</p>
                    {escape(test_case["reply_criteria"])}
                </td>
                <td><pre>{escape(result["output"])}</pre></td>
                <td>{self._render_code_grade(result["code_grade"])}</td>
                <td>{self._render_model_grade(result["model_grade"])}</td>
                <td>{self._render_score(result["score"])}</td>
            </tr>"""

    def _render_code_grade(self, grade: CodeGrade) -> str:
        checks = {
            "Valid JSON": grade["valid_json"],
            "Valid schema": grade["valid_schema"],
            "Category": grade["category_correct"],
            "Priority": grade["priority_correct"],
        }
        items = "".join(f"<li>{'✅' if passed else '❌'} {label}</li>" for label, passed in checks.items())
        return f'{self._render_score(grade["score"])}<ul class="checks">{items}</ul>'

    def _render_model_grade(self, grade: ModelGrade) -> str:
        weaknesses = "".join(f"<li>{escape(weakness)}</li>" for weakness in grade["weaknesses"])
        weaknesses_html = f"<strong>Weaknesses</strong><ul>{weaknesses}</ul>" if weaknesses else ""
        return f'{self._render_score(grade["score"])}<p>{escape(grade["justification"])}</p>{weaknesses_html}'

    @staticmethod
    def _render_score(score: float) -> str:
        if score >= 8:
            css_class = "score-high"
        elif score <= 5:
            css_class = "score-low"
        else:
            css_class = "score-medium"
        return f'<span class="score {css_class}">{score:g}</span>'
