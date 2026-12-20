import argparse
import os
import re
import subprocess
import sys

from ai_helper import ask_llm


SYSTEM = (
    "You are a senior Python reviewer. "
    "Review only added lines of the git diff. "
    "List at most 5 problems with severity "
    "HIGH, MEDIUM or LOW and suggest fixes."
)

RULES = [
    (r"\beval\(|\bexec\(", "HIGH",
     "eval/exec can execute arbitrary code"),

    (r"(password|secret|api_key)\s*=\s*['\"]", "HIGH",
     "Hard-coded secret"),

    (r"except\s*:", "MEDIUM",
     "Bare except hides errors"),

    (r"==\s*None", "LOW",
     "Use is None"),

    (r"\bprint\(", "LOW",
     "Use logging instead of print"),

    (r"TODO|FIXME", "LOW",
     "Unfinished work"),
]


def get_diff(base):
    result = subprocess.run(
        ["git", "diff", f"{base}...HEAD", "--", "*.py"],
        capture_output=True,
        text=True,
        check=False
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    return result.stdout


def offline_review(diff):
    issues = []
    file = "?"
    line_no = 0

    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            file = line[6:]

        elif line.startswith("@@"):
            match = re.search(r"\+(\d+)", line)
            line_no = int(match.group(1)) - 1 if match else 0

        elif line.startswith("+"):
            line_no += 1

            for pattern, severity, message in RULES:
                if re.search(pattern, line[1:]):
                    issues.append(
                        f"- [{severity}] {file}:{line_no} - {message}"
                    )

        elif line.startswith(" "):
            line_no += 1

    return "\n".join(issues[:5]) if issues else "LGTM - no issues found."


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--out", default="reports/ai_review.md")
    parser.add_argument("--fail-on-high", action="store_true")
    args = parser.parse_args()

    diff = get_diff(args.base)

    if not diff.strip():
        text = "No Python changes to review."
    else:
        answer = ask_llm(SYSTEM, diff)

        if answer:
            text = answer
        else:
            text = "Offline mode\n\n" + offline_review(diff)

    report = "## AI Code Review\n\n" + text + "\n"

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(report)

    print(report)

    if args.fail_on_high and "[HIGH]" in text:
        sys.exit(1)


if __name__ == "__main__":
    main()
