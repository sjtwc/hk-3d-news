"""Structured logging with request correlation."""

import logging
import re
import sys
from typing import Any

import structlog

SECRET_PATTERN = re.compile(
    r"(api[_-]?key|token|authorization|password|secret)([\"']?\s*[:=]\s*)[^\s,\"'}]+",
    re.IGNORECASE,
)


def scrub(value: str) -> str:
    """Remove common secret shapes from log text."""

    return SECRET_PATTERN.sub(r"\1\2[REDACTED]", value)


def configure_logging(level: int = logging.INFO) -> None:
    """Configure JSON logs for the API and workers."""

    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=level)
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> Any:
    """Return a bound structured logger."""

    return structlog.get_logger(name)
