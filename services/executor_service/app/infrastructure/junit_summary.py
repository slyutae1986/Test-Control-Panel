from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class JunitMetrics:
    total: int
    passed: int
    failed: int
    skipped: int
    duration_seconds: float


def parse_junit_xml(path: Path) -> JunitMetrics | None:
    if not path.exists() or not path.is_file():
        return None

    try:
        tree = ET.parse(str(path))
        root = tree.getroot()

        # junit root can be <testsuite> or <testsuites>
        if root.tag == "testsuites":
            suites = root.findall("testsuite")
        else:
            suites = [root]

        total = 0
        failed = 0
        skipped = 0
        duration = 0.0

        for s in suites:
            total += int(s.attrib.get("tests", 0))
            failed += int(s.attrib.get("failures", 0)) + int(s.attrib.get("errors", 0))
            skipped += int(s.attrib.get("skipped", 0))
            duration += float(s.attrib.get("time", 0.0))

        passed = max(total - failed - skipped, 0)
        return JunitMetrics(total=total, passed=passed, failed=failed, skipped=skipped, duration_seconds=duration)
    except Exception:
        return None
