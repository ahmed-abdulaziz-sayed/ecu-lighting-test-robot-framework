"""Robot listener: when a test fails, write the ECU request/response transcript to a file.

Use it with `robot --listener libraries.FailureListener ...` (see the Makefile).
"""

from __future__ import annotations

import re
from pathlib import Path

from robot.libraries.BuiltIn import BuiltIn

ROBOT_LISTENER_API_VERSION = 3
OUT_DIR = Path("results/failure-dumps")


def end_test(data, result) -> None:
    if result.passed:
        return
    try:
        library = BuiltIn().get_library_instance("EcuLibrary")
        lines = library.transcript
    except Exception:  # library not imported in this suite
        lines = []
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", result.longname)
    body = f"Test: {result.longname}\nMessage: {result.message}\n\nTranscript:\n" + "\n".join(lines) + "\n"
    (OUT_DIR / f"{name}.txt").write_text(body)
