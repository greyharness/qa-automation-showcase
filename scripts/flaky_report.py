"""Reads several JUnit XML files from repeated runs and reports tests that flip.

usage: python scripts/flaky_report.py <folder with run-*.xml>
Exits 1 if anything is flaky, so the job shows red.
"""
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def outcomes(xml_path: Path) -> dict[str, str]:
    out = {}
    for case in ET.parse(xml_path).getroot().iter("testcase"):
        name = f"{case.get('classname')}::{case.get('name')}"
        if case.find("skipped") is not None:
            continue  # xfails show up as skipped, they're expected
        failed = case.find("failure") is not None or case.find("error") is not None
        out[name] = "fail" if failed else "pass"
    return out


def main(folder: str) -> int:
    files = sorted(Path(folder).glob("*.xml"))
    if not files:
        print("No run files found.")
        return 1
    history = defaultdict(list)
    for f in files:
        for name, result in outcomes(f).items():
            history[name].append(result)

    flaky = {n: r for n, r in history.items() if len(set(r)) > 1}
    always_failing = [n for n, r in history.items() if set(r) == {"fail"}]

    print(f"## Flaky check: {len(files)} runs, {len(history)} tests\n")
    if flaky:
        print("| Test | Fails | Pattern |\n|---|---|---|")
        for name, res in sorted(flaky.items(), key=lambda kv: -kv[1].count("fail")):
            pattern = "".join("x" if r == "fail" else "." for r in res)
            print(f"| `{name}` | {res.count('fail')}/{len(res)} | `{pattern}` |")
    else:
        print("No flaky tests. Every test gave the same result every run.")
    if always_failing:
        print("\nFailing every run (real failure, not flaky):")
        for n in always_failing:
            print(f"- `{n}`")
    return 1 if flaky else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "runs"))
