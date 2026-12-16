import pytest

from app.analyzers.ruff_analyzer import analyze_with_ruff


def test_ruff_detects_code_quality_issues():
    findings = analyze_with_ruff("tests/fixtures/ruff_sample.py")

    assert len(findings) > 0

    rule_ids = {finding["rule_id"] for finding in findings}

    assert "F401" in rule_ids

    for finding in findings:
        assert finding["category"] == "code_quality"
        assert finding["severity"] == "medium"
        assert finding["source"] == "ruff"
        assert finding["file_path"] == "ruff_sample.py"
        assert finding["line_number"] is not None


def test_ruff_raises_error_for_missing_path():
    with pytest.raises(FileNotFoundError):
        analyze_with_ruff("tests/fixtures/nonexistent.py")
