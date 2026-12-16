import pytest

from app.analyzers.semgrep_analyzer import analyze_with_semgrep


def test_semgrep_detects_sql_injection():
    findings = analyze_with_semgrep("tests/fixtures/semgrep_sample.py")

    assert findings

    sql_findings = [
        finding for finding in findings
        if "python-sql-injection-concatenation" in finding["rule_id"]
    ]

    assert sql_findings

    finding = sql_findings[0]

    assert finding["category"] == "security"
    assert finding["severity"] == "high"
    assert finding["source"] == "semgrep"
    assert finding["file_path"] == "semgrep_sample.py"
    assert finding["line_number"] == 9


def test_semgrep_raises_error_for_missing_path():
    with pytest.raises(FileNotFoundError):
        analyze_with_semgrep("tests/fixtures/nonexistent.py")
