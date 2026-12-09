#!/usr/bin/env python3
"""Combine legacy evidence checks without asserting real experiment success."""
import argparse
import json
import sys
from pathlib import Path

import verify_lab_integrity as integrity
import verify_lab_metadata as metadata

BOUNDARIES = (
    "Manifest authenticity and root environment.json integrity are not verified.",
    "Chronology, probe behavior, root cause, recovery and data plane are not verified.",
    "Only static legacy collector phase directories are supported.",
)


def report(root):
    result = {
        "schema_version": 1,
        "scenario": None,
        "status": "NOT_VERIFIED",
        "metadata": "NOT_VERIFIED",
        "phases": {},
        "data_plane": "NOT_VERIFIED",
        "boundaries": list(BOUNDARIES),
    }
    environment_path = root / "environment.json"
    try:
        if root.is_symlink() or not root.is_dir():
            return result
        if environment_path.is_symlink() or not environment_path.is_file():
            return result
        environment = metadata.read_object(environment_path)
        scenario = environment.get("scenario")
        if not isinstance(scenario, str) or scenario not in metadata.PHASES:
            return result
        result["scenario"] = scenario
        for phase in metadata.PHASES[scenario]:
            try:
                integrity.verify(root / phase)
            except (OSError, ValueError):
                result["phases"][phase] = "NOT_VERIFIED"
            else:
                result["phases"][phase] = "PASS"
        if all(value == "PASS" for value in result["phases"].values()):
            metadata.verify(root)
            result["metadata"] = "PASS"
            result["status"] = "OFFLINE_CHECKS_PASS"
    except (OSError, ValueError):
        pass
    return result


def markdown(result):
    lines = [
        "# Evidence report (offline)",
        "",
        f"- Scenario: {result['scenario'] or 'NOT_VERIFIED'}",
        f"- Status: {result['status']}",
        f"- Metadata: {result['metadata']}",
        f"- Data plane: {result['data_plane']}",
        "",
        "| Phase | Integrity |",
        "| --- | --- |",
    ]
    for phase, state in result["phases"].items():
        lines.append(f"| {phase} | {state} |")
    lines.extend(["", "## Verification boundaries", ""])
    lines.extend(f"- {item}" for item in result["boundaries"])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    result = report(args.run_directory)
    print(json.dumps(result, indent=2) if args.format == "json" else markdown(result))
    return 0 if result["status"] == "OFFLINE_CHECKS_PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
