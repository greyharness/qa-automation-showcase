"""Labels every failure so you know where to look first.

APP   the thing under test behaved wrong (wrong value, wrong status code)
TEST  the test couldn't do its job (element not found, timing, test bug)
ENV   the site or network wasn't there (connection errors, 5xx)
"""
import os
import re

ENV_SIGNS = (
    "ConnectionError", "ConnectTimeout", "ReadTimeout", "net::ERR_", "NS_ERROR_",
    "503 Service", "502 Bad Gateway", "504 Gateway",
)
SERVER_ERROR = re.compile(r"status_code.*\b5\d\d\b|\b5\d\d\b.*status_code")


def classify(report) -> str:
    text = str(report.longrepr)
    if any(s in text for s in ENV_SIGNS) or SERVER_ERROR.search(text):
        return "ENV"
    if report.when != "call":  # broke in setup or teardown, so the test never really ran
        return "TEST"
    if "AssertionError" in text or "\nE       assert " in text or text.startswith("assert "):
        return "APP"
    return "TEST"  # timeouts, missing elements, exceptions in test code


def pytest_runtest_logreport(report):
    if report.failed and not hasattr(report, "wasxfail"):
        report.verdict = classify(report)
        report.sections.append(("verdict", report.verdict))


def pytest_terminal_summary(terminalreporter):
    failed = terminalreporter.stats.get("failed", []) + terminalreporter.stats.get("error", [])
    if not failed:
        return
    rows = sorted((getattr(r, "verdict", None) or classify(r), r.nodeid) for r in failed)
    terminalreporter.section("verdicts")
    for v, nodeid in rows:
        terminalreporter.write_line(f"{v:5} {nodeid}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf8") as f:
            f.write("### Failure verdicts\n\n| Verdict | Test |\n|---|---|\n")
            f.writelines(f"| {v} | `{n}` |\n" for v, n in rows)
