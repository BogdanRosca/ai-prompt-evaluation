"""Builds an HTML page from the evaluation results."""
from html import escape
from pathlib import Path
from string import Template

from schemas.results import CodeGrade, ModelGrade, Result, Summary

TEMPLATE_FILE = Path(__file__).parent / "report_template.html"
PASS_SCORE = 7


def summary_stats(summary: Summary, results: list[Result]) -> dict[str, str]:
    """The headline numbers, formatted for display."""
    passed = sum(result["score"] >= PASS_SCORE for result in results)
    return {
        "Test cases": str(len(results)),
        "Average score": f"{summary['score']:.1f} / 10",
        f"Pass rate (≥{PASS_SCORE})": f"{passed / len(results):.0%}",
        "Code score": f"{summary['code_score']:.1f} / 10",
        "Model score": f"{summary['model_score']:.1f} / 10",
        "Category accuracy": f"{summary['category_accuracy']:.0%}",
        "Priority accuracy": f"{summary['priority_accuracy']:.0%}",
    }


class HtmlReport:
    def __init__(self, version: str, summary: Summary, results: list[Result]) -> None:
        self.version = version
        self.summary = summary
        self.results = results

    def save(self, output_file: Path) -> None:
        output_file.write_text(self.render(), encoding="utf-8")

    def render(self) -> str:
        template = Template(TEMPLATE_FILE.read_text(encoding="utf-8"))
        return template.substitute(
            title=escape(f"Prompt Evaluation Report: {self.version}"),
            stats=self._render_stats(),
            rows="".join(self._render_row(result) for result in self.results),
        )

    def _render_stats(self) -> str:
        return "".join(
            f'<div class="stat-box"><div>{label}</div><div class="stat-value">{value}</div></div>'
            for label, value in summary_stats(self.summary, self.results).items()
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
