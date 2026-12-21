import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
WORKFLOWS = (
    "build-tests.yml",
    "coverage.yml",
    "license_check.yml",
    "lint.yml",
    "repo-health.yml",
)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="ovos-ui-enclosure-protocol#10",
)
def test_dev_push_triggers_cover_build_test_and_hygiene_workflows():
    for name in WORKFLOWS:
        text = (ROOT / ".github" / "workflows" / name).read_text()
        push = re.search(r"(?ms)^  push:\s*\n(.*?)(?=^  [a-zA-Z_]+:|\Z)", text)
        assert push, f"{name} has no push trigger"
        assert re.search(r"\bdev\b", push.group(1)), f"{name} does not run on dev pushes"
