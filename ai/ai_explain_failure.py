import argparse
import os

from ai_helper import ask_llm

SYSTEM = (
    "You are a CI assistant helping a software engineering student. "
    "Read the pytest output and explain the following: "
    "1. Failed tests "
    "2. Root cause "
    "3. Suggested fix "
    "4. Confidence level. "
    "Use at most 150 words. Do not invent missing details."
)


def failure_section(log: str) -> str:
    start = log.find("= FAILURES =")
    return log[start:] if start != -1 else log[-4000:]


def offline_summary(log: str) -> str:
    failed = [
        line for line in log.splitlines()
        if line.startswith(("FAILED", "ERROR"))
    ]

    errors = [
        line for line in log.splitlines()
        if line.startswith("E ")
    ][:6]

    if not failed:
        return "No failed tests found."

    return (
        "**Failed tests:**\n"
        + "\n".join(f"- {line}" for line in failed)
        + "\n\n**Error lines:**\n"
        + "\n".join(errors)
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument(
        "--out", default="reports/ai_failure_report.md"
    )
    args = parser.parse_args()

    if not os.path.exists(args.log):
        text = "No test log found. Check Setup or Lint stage."
    else:
        with open(args.log, encoding="utf-8", errors="replace") as f:
            log = f.read()

        answer = ask_llm(SYSTEM, failure_section(log))

        if answer:
            text = answer
        else:
            text = "Offline mode\n\n" + offline_summary(log)

    report = "## AI Failure Explanation\n\n" + text + "\n"

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(report)

    print(report)


if __name__ == "__main__":
    main()
