from __future__ import annotations

from enum import Enum
from typing import Any


class Status(str, Enum):
    OK = "ok"
    WARNING = "warning"
    ERROR = "error"


def ok(result: Any) -> dict:
    return {"status": Status.OK.value, "result": result}


def warning(result: Any, reason: str, suggested: str) -> dict:
    return {"status": Status.WARNING.value, "result": result,
            "warning": {"reason": reason, "suggested": suggested}}


def error(code: str, reason: str, hint: str) -> dict:
    return {"status": Status.ERROR.value,
            "error": {"code": code, "reason": reason, "hint": hint}}


def exit_code_for(status: Status) -> int:
    return 0 if status in (Status.OK, Status.WARNING) else 1
