from __future__ import annotations

import shlex
import subprocess
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class EngineRunResult:
    exit_code: int
    duration_seconds: float
    stdout: str
    stderr: str


def run_engine_command(*, cmd: list[str], workdir: str) -> EngineRunResult:
    t0 = time.time()
    p = subprocess.run(
        cmd,
        cwd=workdir,
        capture_output=True,
        text=True,
    )
    return EngineRunResult(
        exit_code=int(p.returncode),
        duration_seconds=float(time.time() - t0),
        stdout=p.stdout or "",
        stderr=p.stderr or "",
    )


def build_engine_cmd(cmd_template: str, test_suite_key: str) -> list[str]:
    # template like: "python -m engine.runner --testset {test_suite_key}"
    rendered = cmd_template.format(test_suite_key=test_suite_key)
    return shlex.split(rendered)
