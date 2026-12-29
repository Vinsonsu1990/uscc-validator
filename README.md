# uscc-validator

Validate a Chinese **Unified Social Credit Code** (统一社会信用代码) — the 18-character number on every mainland China business licence.

This is the number buyers are told to ask a supplier for. Most of the time it is copied by hand from a photo or a chat message, and one wrong character makes the whole record useless: you paste it into the national registry, get no result, and cannot tell whether the supplier is fake or you mistyped. The code carries its own check character, so a wrong code can be caught offline in a millisecond.

Python and JavaScript, no dependencies.

## What the 18 characters are

Per GB 32100-2015:

| Position | Meaning |
|---|---|
| 1 | Registration authority (1 institutional establishment, 5 civil affairs, 9 market regulation, Y other) |
| 2 | Entity type |
| 3–8 | Administrative division of the registering authority |
| 9–17 | Subject identifier |
| 18 | Check character |

A code is not a random ID: `91` + `330100` already tells you this is an enterprise registered in Hangzhou, Zhejiang. The check character is computed over the first 17 characters with fixed weights modulo 31, over an alphabet that omits `I O S V Z` so a code cannot be misread as another valid code.

## Python

```python
from uscc_validator import validate, parse, check_char

validate("91330100716105852F")   # True
validate("91330100716105852E")   # False — check character is wrong

info = parse("91330100716105852F")
info.entity_type      # 'Enterprise (企业)'
info.province         # 'Zhejiang'
info.region_code      # '330100'
info.check_char_valid # True

# You have 17 characters and need the 18th (e.g. reconstructing a truncated code):
check_char("91330100716105852")  # 'F'
```

`parse(..., strict=True)` raises instead of reporting `check_char_valid=False`, for pipelines that should stop on a bad code. `validate()` never raises — junk input is simply `False`.

## JavaScript

```js
const { validate, parse } = require('./uscc.js');

validate('91330100716105852F'); // true
parse('91330100716105852F').entityType; // 'Enterprise (企业)'
```

The same file works in the browser — no build step, no dependencies.

## Install

Not on PyPI, so install from the repository itself:

```
pip install git+https://github.com/Vinsonsu1990/uscc-validator.git
```

From a clone, the same thing locally:

```
git clone https://github.com/Vinsonsu1990/uscc-validator.git
cd uscc-validator
pip install .
```

Nothing to configure, and no network call — the library never contacts a registry.

## What this does NOT tell you

A valid code proves the string is well formed. It does **not** prove the company exists, is still trading, or is the entity you are paying. Registration status, business scope, the abnormal-operations list and the annual report live behind the national registry (gsxt.gov.cn), which is Chinese-only and guarded by a sliding-puzzle captcha.

Two useful entry points:

- Online checker, no install: <https://vehun.com/uscc-check>
- If you would rather have the registry record pulled and translated into one page: <https://vehun.com/snapshot> (free, three a day)

Maintained by [VEHUN](https://vehun.com) — public-record verification of Chinese suppliers, Chaozhou, Guangdong.

## Tests

```
python -m unittest -v test_core
```

12 tests, including a real registration entry (`91330100716105852F`) whose check character the implementation has to reproduce. All 12 pass against Python 3.14 on Windows and on the Linux box this README was last checked from.

## Licence

MIT.
