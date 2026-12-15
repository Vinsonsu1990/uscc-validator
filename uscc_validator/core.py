"""Validate Chinese Unified Social Credit Codes (统一社会信用代码).

Spec: GB 32100-2015. An 18-character code is:

    1      registration authority (登记管理部门)
    2      entity type (机构类别)
    3-8    administrative division of the registering authority
    9-17   subject identifier
    18     check character

The alphabet deliberately omits I, O, S, V and Z so that a code cannot be
misread or mistyped as another valid code.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, Optional

__all__ = [
    "CHARSET",
    "WEIGHTS",
    "UsccError",
    "validate",
    "check_char",
    "normalize",
    "parse",
    "UsccInfo",
]

CHARSET = "0123456789ABCDEFGHJKLMNPQRTUWXY"
WEIGHTS = (1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25, 13, 8, 24, 10, 30, 28)

AUTHORITY: Dict[str, str] = {
    "1": "Institutional establishment authority (机构编制)",
    "5": "Civil affairs authority (民政)",
    "9": "Market regulation authority (工商/市场监管)",
    "Y": "Other authority (其他)",
    "N": "Agriculture cooperative authority (农业)",
}

ENTITY_TYPE: Dict[str, str] = {
    "11": "Government organ (机关)",
    "12": "Public institution (事业单位)",
    "13": "Mass organisation under central establishment control (群众团体)",
    "19": "Other entity under institutional establishment control (其他)",
    "51": "Social organisation (社会团体)",
    "52": "Private non-enterprise unit (民办非企业单位)",
    "53": "Foundation (基金会)",
    "91": "Enterprise (企业)",
    "92": "Individual business / sole trader (个体工商户)",
    "93": "Farmers' professional cooperative (农民专业合作社)",
    "N1": "Farmers' professional cooperative (农民专业合作社)",
}

PROVINCE: Dict[str, str] = {
    "11": "Beijing", "12": "Tianjin", "13": "Hebei", "14": "Shanxi",
    "15": "Inner Mongolia", "21": "Liaoning", "22": "Jilin", "23": "Heilongjiang",
    "31": "Shanghai", "32": "Jiangsu", "33": "Zhejiang", "34": "Anhui",
    "35": "Fujian", "36": "Jiangxi", "37": "Shandong", "41": "Henan",
    "42": "Hubei", "43": "Hunan", "44": "Guangdong", "45": "Guangxi",
    "46": "Hainan", "50": "Chongqing", "51": "Sichuan", "52": "Guizhou",
    "53": "Yunnan", "54": "Tibet", "61": "Shaanxi", "62": "Gansu",
    "63": "Qinghai", "64": "Ningxia", "65": "Xinjiang", "71": "Taiwan",
    "81": "Hong Kong", "82": "Macao", "91": "Registered outside mainland China",
}


class UsccError(ValueError):
    """Raised when a string cannot be a unified social credit code."""


@dataclass(frozen=True)
class UsccInfo:
    code: str
    check_char: str
    check_char_valid: bool
    authority: Optional[str]
    authority_code: str
    entity_type: Optional[str]
    entity_type_code: str
    region_code: str
    province: Optional[str]

    def as_dict(self) -> dict:
        return asdict(self)


def normalize(raw: str) -> str:
    """Uppercase, and drop the spaces, hyphens and full-width brackets people paste."""
    if not isinstance(raw, str):
        raise UsccError("code must be a string")
    cleaned = (
        raw.strip()
        .replace(" ", "")
        .replace("\u3000", "")
        .replace("-", "")
        .replace("—", "")
        .replace("(", "")
        .replace(")", "")
        .replace("（", "")
        .replace("）", "")
    )
    return cleaned.upper()


def _to_value(ch: str) -> int:
    try:
        return CHARSET.index(ch)
    except ValueError as exc:
        raise UsccError(f"character {ch!r} is not in the GB 32100 alphabet") from exc


def check_char(first17: str) -> str:
    """Return the check character for the first 17 characters."""
    first17 = normalize(first17)
    if len(first17) != 17:
        raise UsccError("need exactly 17 characters to compute a check character")
    total = sum(_to_value(ch) * w for ch, w in zip(first17, WEIGHTS))
    remainder = total % 31
    index = (31 - remainder) % 31
    return CHARSET[index]


def validate(raw: str) -> bool:
    """True only if the string is structurally valid *and* its check character matches."""
    try:
        code = normalize(raw)
    except UsccError:
        return False
    if len(code) != 18:
        return False
    if any(ch not in CHARSET for ch in code):
        return False
    if code[0] not in AUTHORITY:
        return False
    return check_char(code[:17]) == code[17]


def parse(raw: str, strict: bool = False) -> UsccInfo:
    """Break a code into its parts without judging whether the entity exists.

    strict=True raises on a bad length, alphabet or check character; the default
    returns the parts with check_char_valid=False so you can report precisely
    what is wrong instead of losing the rest of the code.
    """
    code = normalize(raw)
    if len(code) != 18:
        raise UsccError(f"expected 18 characters, got {len(code)}")
    for ch in code:
        _to_value(ch)  # raises with the offending character named

    expected = check_char(code[:17])
    ok = expected == code[17]
    if strict and not ok:
        raise UsccError(f"check character should be {expected}, code has {code[17]}")

    authority_code = code[0]
    entity_code = code[:2]
    region_code = code[2:8]
    return UsccInfo(
        code=code,
        check_char=expected,
        check_char_valid=ok,
        authority=AUTHORITY.get(authority_code),
        authority_code=authority_code,
        entity_type=ENTITY_TYPE.get(entity_code),
        entity_type_code=entity_code,
        region_code=region_code,
        province=PROVINCE.get(region_code[:2]),
    )
