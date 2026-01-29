from __future__ import annotations

import argparse
import os
import subprocess
from typing import List


def run(testset: str, workdir: str) -> int:
    """
    Minimal runner:
    - assume 'workdir' contains pytest tests
    - map 'testset' -> pytest marker (can evolve later)
    """
    marker = testset
    cwd = os.path.abspath(workdir)

    cmd: List[str] = [
        "python",
        "-m",
        "pytest",
        "-q",
        "-m",
        marker,
    ]

    p = subprocess.run(cmd, cwd=cwd)
    return int(p.returncode)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--testset", required=True, help="pytest marker name")
    parser.add_argument("--workdir", default=os.getcwd(), help="where tests live (default: cwd)")
    args = parser.parse_args()
    return run(testset=args.testset, workdir=args.workdir)


if __name__ == "__main__":
    raise SystemExit(main())
