import pytest

from app.analyzers.semgrep_analyzer import analyze_with_semgrep


def test_semgrep_returns_list_of_findings():
    findings = analyze_with_semgrep(
        "tests/fixtures/semgrep_sample.py"
    )

    assert isinstance(findings, list)

    for finding in findings:
        assert finding["category"] == "security"
        assert finding["source"] == "semgrep"
        assert finding["severity"] in ("high", "medium", "low")
        assert finding["rule_id"]
        assert finding["file_path"]


def test_semgrep_raises_error_for_missing_path():
    with pytest.raises(FileNotFoundError):
        analyze_with_semgrep("tests/fixtures/nonexistent.py")
