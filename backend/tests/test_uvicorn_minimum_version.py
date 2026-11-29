"""Guard the uvicorn dependency floor and the documented Python floor.

uvicorn 0.55.0 drops Python 3.10 support (it now requires Python >= 3.11),
so the backend must not keep resolving to an older uvicorn or advertise a
Python version that uvicorn 0.55.0 no longer supports.

Runs with either ``python -m unittest`` or ``pytest``.
"""

import re
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent


def _requirement_lines():
    text = (BACKEND_DIR / "requirements.txt").read_text(encoding="utf-8")
    return [line.split("#", 1)[0].strip() for line in text.splitlines()]


def _uvicorn_requirement():
    for line in _requirement_lines():
        if re.match(r"^uvicorn(\[[^\]]*\])?\s*(.*)$", line):
            return line
    raise AssertionError("uvicorn is not listed in backend/requirements.txt")


class UvicornMinimumVersionTest(unittest.TestCase):
    def test_uvicorn_requirement_allows_0_55_0(self):
        requirement = _uvicorn_requirement()
        match = re.search(r">=\s*(\d+)\.(\d+)\.(\d+)", requirement)
        self.assertIsNotNone(
            match, f"uvicorn requirement has no '>=' floor: {requirement!r}"
        )
        self.assertGreaterEqual(
            tuple(int(part) for part in match.groups()),
            (0, 55, 0),
            f"uvicorn floor must be >= 0.55.0 (Python 3.11+), got {requirement!r}",
        )

    def test_readme_does_not_advertise_python_3_10(self):
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertRegex(
            readme,
            r"Python 3\.11\+",
            "README must document Python 3.11+ as the minimum",
        )
        self.assertNotRegex(
            readme,
            r"Python 3\.10\+",
            "README still advertises Python 3.10+, which uvicorn 0.55.0 dropped",
        )


if __name__ == "__main__":
    unittest.main()
