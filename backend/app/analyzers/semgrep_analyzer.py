import json
import subprocess
from pathlib import Path
from typing import Any


def analyze_with_semgrep(target_path: str | Path) -> list[dict[str, Any]]:
    """Run Semgrep security rules and convert results into PR Guardian findings."""

    target = Path(target_path).resolve()

    if not target.exists():
        raise FileNotFoundError(f"Target path does not exist: {target}")

    result = subprocess.run(
        [
            "semgrep",
            "scan",
            "--config",
            "p/security-audit",
            "--json",
            "--quiet",
            str(target),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode not in (0, 1):
        raise RuntimeError(
            f"Semgrep execution failed: {result.stderr.strip()}"
        )

    try:
        report = json.loads(result.stdout or "{}")
    except json.JSONDecodeError as exc:
        raise RuntimeError("Semgrep returned invalid JSON output") from exc

    findings = []

    for item in report.get("results", []):
        extra = item.get("extra") or {}
        metadata = extra.get("metadata") or {}
        severity_value = str(extra.get("severity", "WARNING")).upper()

        severity = {
            "ERROR": "high",
            "WARNING": "medium",
            "INFO": "low",
        }.get(severity_value, "medium")

        file_path = item.get("path", str(target))

        try:
            file_path = str(
                Path(file_path).resolve().relative_to(target)
                if target.is_dir()
                else Path(file_path).resolve().relative_to(Path.cwd())
            )
        except ValueError:
            file_path = str(file_path)

        findings.append(
            {
                "category": "security",
                "severity": severity,
                "title": extra.get("message", "Security issue detected")[:450],
                "description": extra.get("message", "Security issue detected"),
                "file_path": file_path,
                "line_number": (item.get("start") or {}).get("line"),
                "code_snippet": (extra.get("lines") or "").strip() or None,
                "recommendation": metadata.get(
                    "technology",
                    "Review this security finding and apply the recommended remediation.",
                ),
                "suggested_fix": None,
                "rule_id": item.get("check_id", "SEMGREP"),
                "source": "semgrep",
            }
        )

    return findings
