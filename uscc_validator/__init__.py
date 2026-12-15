"""uscc_validator — validate Chinese Unified Social Credit Codes (GB 32100-2015)."""

from .core import (  # noqa: F401
    CHARSET,
    WEIGHTS,
    UsccError,
    UsccInfo,
    check_char,
    normalize,
    parse,
    validate,
)

__version__ = "1.0.0"
