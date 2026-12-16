import pytest

from app.services.analysis_service import analyze_codebase


def test_analysis_service_combines_findings():
    result = analyze_codebase("tests/fixtures")

    assert isinstance(result, dict)
    assert result["total_findings"] == len(result["findings"])
    assert result["total_findings"] > 0
    assert len(result["ruff_findings"]) > 0
    assert isinstance(result["semgrep_findings"], list)
    assert sum(result["severity_counts"].values()) == result["total_findings"]


def test_analysis_service_raises_error_for_missing_path():
    with pytest.raises(FileNotFoundError):
        analyze_codebase("tests/fixtures/missing")
