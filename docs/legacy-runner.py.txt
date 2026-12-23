#!/usr/bin/env python3
"""
Run every pipeline and write the combined summary (the Table 5.1 equivalent).

    python run_all.py                    # everything
    python run_all.py --only ips ids     # a subset
    python run_all.py --skip mawilab     # everything but one

Each pipeline is independent, so a missing dataset stops that pipeline only.
"""

from __future__ import annotations

import argparse
import sys
import traceback

from thesislib import evaluation

PIPELINES = {
    "ips": ("Stratosphere IPS / CTU-13", "pipelines.ctu13_ips"),
    "ids": ("CIC-IDS-2017", "pipelines.cicids_ids"),
    "mawilab": ("MAWILab anomaly detection", "pipelines.mawilab_anomaly"),
    "logs": ("CloudTrail API monitoring", "pipelines.cloudtrail_logs"),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=list(PIPELINES),
                        help="run only these pipelines")
    parser.add_argument("--skip", nargs="+", choices=list(PIPELINES),
                        default=[], help="skip these pipelines")
    args = parser.parse_args()

    selected = args.only or list(PIPELINES)
    selected = [name for name in selected if name not in args.skip]

    failures = []
    for name in selected:
        title, module_path = PIPELINES[name]
        try:
            module = __import__(module_path, fromlist=["run"])
            module.run()
        except FileNotFoundError as exc:
            print(f"\n[skipped] {title}: {exc}")
            failures.append((name, "data not found"))
        except Exception:
            print(f"\n[failed] {title}:")
            traceback.print_exc()
            failures.append((name, "error"))

    evaluation.dump_all()

    if failures:
        print("\nPipelines that did not complete:")
        for name, reason in failures:
            print(f"  - {PIPELINES[name][0]}: {reason}")
    return 1 if len(failures) == len(selected) else 0


if __name__ == "__main__":
    sys.exit(main())
