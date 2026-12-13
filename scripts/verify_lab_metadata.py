#!/usr/bin/env python3
"""Check legacy collector metadata offline; never certify data-plane evidence."""
import argparse
import json
import re
import sys
from pathlib import Path

PHASES = {
    "dns": ("baseline", "fault", "recovery"),
    "service": ("baseline", "fault", "recovery"),
    "network-policy": ("baseline", "ingress", "egress", "additive", "recovery"),
}


def read_object(path):
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path.name}: expected JSON object")
    return value


def verify(root):
    environment = read_object(root / "environment.json")
    run_id = environment.get("run_id")
    scenario = environment.get("scenario")
    if not isinstance(run_id, str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", run_id
    ) or run_id != root.name:
        raise ValueError("environment run_id does not match evidence directory")
    if not isinstance(scenario, str) or scenario not in PHASES:
        raise ValueError("scenario has no supported metadata contract")
    for phase in PHASES[scenario]:
        record = read_object(root / phase / "phase-status.json")
        for key, expected in (("run_id", run_id), ("scenario", scenario),
                              ("phase", phase)):
            if record.get(key) != expected:
                raise ValueError(f"{phase}: mismatched {key}")
        code = record.get("probe_exit_code")
        if type(code) is not int or code != 0 or record.get("probe_status") != "PASS":
            raise ValueError(f"{phase}: probe is not a verified PASS")
    return len(PHASES[scenario])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    args = parser.parse_args()
    try:
        count = verify(args.run_directory)
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"NOT_VERIFIED: {exc}", file=sys.stderr)
        return 1
    print(f"METADATA_PASS: {count} required phases; "
          "hashes, chronology, probes, root cause and data plane NOT_VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
