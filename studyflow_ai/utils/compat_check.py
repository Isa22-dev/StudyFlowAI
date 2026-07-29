from __future__ import annotations

import ast
from pathlib import Path
import re


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PYTHON_TARGETS = [
    PROJECT_ROOT / "main.py",
    PROJECT_ROOT / "app.py",
    *[
        path
        for path in PROJECT_ROOT.joinpath("studyflow_ai").rglob("*.py")
        if path.name != "compat_check.py"
    ],
]

FORBIDDEN_PATTERNS = {
    "ft.sleep": re.compile(r"ft\.sleep"),
    "ft.app": re.compile(r"ft\.app\s*\("),
    "Container constraints": re.compile(r"constraints\s*="),
    "button text kwarg": re.compile(r"ft\.(OutlinedButton|ElevatedButton|FilledButton|TextButton)\(\s*text="),
}


def run() -> list[str]:
    errors: list[str] = []
    for path in PYTHON_TARGETS:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        try:
            ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            errors.append(f"{path}: syntax error: {exc}")
        for label, pattern in FORBIDDEN_PATTERNS.items():
            if pattern.search(text):
                errors.append(f"{path}: forbidden pattern: {label}")
    return errors


if __name__ == "__main__":
    issues = run()
    if issues:
        print("Compatibility check failed:")
        for issue in issues:
            print(f"- {issue}")
        raise SystemExit(1)
    print("Compatibility check passed.")
