import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def analyze_with_ruff(target_path: str | Path) -> list[dict[str, Any]]:
    """Run Ruff and convert its diagnostics into PR Guardian findings."""

    target = Path(target_path).resolve()

    if not target.exists():
        raise FileNotFoundError(f"Target path does not exist: {target}")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "ruff",
            "check",
            "--output-format",
            "json",
            str(target),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode not in (0, 1):
        raise RuntimeError(
            f"Ruff execution failed: {result.stderr.strip()}"
        )

    try:
        diagnostics = json.loads(result.stdout or "[]")
    except json.JSONDecodeError as exc:
        raise RuntimeError("Ruff returned invalid JSON output") from exc

    findings = []

    for item in diagnostics:
        location = item.get("location") or {}
        line_number = location.get("row")
        file_path = item.get("filename", str(target))

        try:
            base_path = target if target.is_dir() else target.parent
            file_path = str(
                Path(file_path).resolve().relative_to(base_path)
            )
        except ValueError:
            file_path = str(Path(file_path).resolve())

        code_snippet = None

        if line_number:
            source_file = Path(item.get("filename", ""))
            try:
                lines = source_file.read_text(
                    encoding="utf-8"
                ).splitlines()
                if 0 < line_number <= len(lines):
                    code_snippet = lines[line_number - 1].strip()
            except (OSError, UnicodeError):
                pass

        rule = item.get("code") or "RUFF"
        message = item.get("message", "Code quality issue detected")
        fix = item.get("fix") or {}

        findings.append(
            {
                "category": "code_quality",
                "severity": "medium",
                "title": f"{rule}: {message[:450]}",
                "description": message,
                "file_path": file_path,
                "line_number": line_number,
                "code_snippet": code_snippet,
                "recommendation": (
                    "Review this Ruff diagnostic and update the code "
                    "to follow Python quality and style best practices."
                ),
                "suggested_fix": fix.get("message"),
                "rule_id": rule,
                "source": "ruff",
            }
        )

    return findings
