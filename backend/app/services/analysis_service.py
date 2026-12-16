from pathlib import Path
from typing import Any

from app.analyzers.ruff_analyzer import analyze_with_ruff
from app.analyzers.semgrep_analyzer import analyze_with_semgrep


def analyze_codebase(target_path: str | Path) -> dict[str, Any]:
    """Run all configured analyzers and combine their findings."""

    target = Path(target_path)

    if not target.exists():
        raise FileNotFoundError(f"Target path does not exist: {target}")

    ruff_findings = analyze_with_ruff(target)
    semgrep_findings = analyze_with_semgrep(target)

    all_findings = ruff_findings + semgrep_findings

    severity_counts = {
        "high": 0,
        "medium": 0,
        "low": 0,
    }

    for finding in all_findings:
        severity = finding.get("severity", "medium")
        if severity in severity_counts:
            severity_counts[severity] += 1

    return {
        "target": str(target),
        "total_findings": len(all_findings),
        "severity_counts": severity_counts,
        "ruff_findings": ruff_findings,
        "semgrep_findings": semgrep_findings,
        "findings": all_findings,
    }
