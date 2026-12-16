#!/usr/bin/env python3
"""Fail-closed summary for local Gradle JVM JUnit XML reports."""
from pathlib import Path
import argparse
import json
import xml.etree.ElementTree as ET


def summarize(directory: Path, minimum: int) -> dict:
    if minimum < 1:
        raise ValueError("minimum must be positive")
    paths = sorted(directory.rglob("TEST-*.xml"))
    if not paths:
        raise ValueError("No JUnit XML reports")
    counts = dict(tests=0, failures=0, errors=0, skipped=0)
    identities = set()
    for path in paths:
        root = ET.parse(path).getroot()
        if root.tag != "testsuite":
            raise ValueError("Expected a Gradle testsuite root")
        suite = dict(tests=0, failures=0, errors=0, skipped=0)
        for case in root.findall("testcase"):
            name = (case.get("classname"), case.get("name"))
            if not all(name) or name in identities:
                raise ValueError("Missing or duplicate test identity")
            identities.add(name)
            suite["tests"] += 1
            for tag, key in (("failure", "failures"), ("error", "errors"), ("skipped", "skipped")):
                if case.find(tag) is not None:
                    suite[key] += 1
        for key, value in suite.items():
            if key not in root.attrib or int(root.attrib[key]) != value:
                raise ValueError(f"JUnit declared {key} mismatch")
            counts[key] += value
    if counts["tests"] < minimum:
        raise ValueError(f"JVM test count below baseline: {counts['tests']} < {minimum}")
    if any(counts[key] for key in ("failures", "errors", "skipped")):
        raise ValueError(f"Unsuccessful JVM tests: {counts}")
    return counts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--minimum", required=True, type=int)
    args = parser.parse_args()
    try:
        counts = summarize(args.directory, args.minimum)
    except (OSError, ValueError, ET.ParseError) as exc:
        parser.exit(1, f"JUnit validation failed: {exc}\n")
    print(json.dumps(counts, sort_keys=True))
    print("JVM_REPORT_GATE=PASS")


if __name__ == "__main__":
    main()
