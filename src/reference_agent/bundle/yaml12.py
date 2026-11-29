# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""A small YAML 1.2 core-schema loader for OKF frontmatter.

OKF §4 requires the YAML 1.2 core schema. PyYAML implements YAML 1.1, whose
resolvers turn `on`, `yes`, and `010` into a boolean and an octal integer, and
turn `2026-06-30T14:00:00Z` into a `datetime`. OKF wants all of those to stay
the text that the author wrote.

This module is duplicated in `skills/okf-consume/scripts/scan.py` and
`skills/okf-generate/scripts/validate.py` because those scripts must run with
only PyYAML available; they cannot import `reference_agent`. The three copies
are pinned to one fixture in `tests/test_yaml12.py` so they cannot drift.

The core schema (https://yaml.org/spec/1.2.2/#103-core-schema) keeps:

    null  ~  true  false  integers  0x…  0o…  floats  .inf  .nan

and does **not** define `on`/`off`/`yes`/`no`/`y`/`n` as booleans, leading-zero
octal, `_` digit separators, or sexagesimal `12:30`. Those are the 1.1 extras
removed here.
"""

from __future__ import annotations

import re

import yaml

# YAML 1.2 core schema patterns.
_NULL_RE = re.compile(r"^(?:~|null|Null|NULL|)$")
_BOOL_RE = re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$")
# YAML 1.2 core: a leading zero is not a valid decimal int except "0" itself,
# so `010` stays a string (it was octal in 1.1).
_INT_RE = re.compile(r"^[-+]?(?:0|[1-9][0-9]*|0o[0-7]+|0x[0-9a-fA-F]+)$")
_FLOAT_RE = re.compile(
    r"^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?"
    r"|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$"
)


def _construct_null(loader: yaml.SafeLoader, node: yaml.Node) -> None:
    return None


def _construct_bool(loader: yaml.SafeLoader, node: yaml.Node) -> bool:
    return loader.construct_scalar(node).lower() == "true"


def _construct_int(loader: yaml.SafeLoader, node: yaml.Node) -> int:
    """Build an int from a 1.2 core scalar, including a signed prefix.

    `_INT_RE` allows a sign before an octal or hex prefix (`-0o17`), so the
    sign has to be split off before the base is chosen. Testing
    `text.startswith("0o")` first would fall through to `int("-0o17", 10)`
    and raise.
    """
    text = loader.construct_scalar(node)
    sign = 1
    if text[:1] in ("+", "-"):
        if text[0] == "-":
            sign = -1
        text = text[1:]
    if text.startswith("0o"):
        return sign * int(text[2:], 8)
    if text.startswith("0x"):
        return sign * int(text[2:], 16)
    return sign * int(text, 10)


def _construct_float(loader: yaml.SafeLoader, node: yaml.Node) -> float:
    """Build a float, including the 1.2 core `.inf` and `.nan` forms.

    `float(".inf")` raises, so the special forms have to be mapped
    explicitly. The value is lowercased first, which is why a single `.inf`
    comparison covers `.Inf` and `.INF` too.
    """
    text = loader.construct_scalar(node).lower()
    if text in ("inf", "+inf", ".inf", "+.inf"):
        return float("inf")
    if text in ("-inf", "-.inf"):
        return float("-inf")
    if text in ("nan", ".nan"):
        return float("nan")
    return float(text)


class OKFLoader(yaml.SafeLoader):
    """SafeLoader with the 1.2 core resolvers and no timestamp resolver.

    Timestamps stay strings so that a parse/serialize round-trip does not
    rewrite the author's form. Duplicate keys are rejected by `validate.py`
    through the same `construct_mapping` hook it already overrides.
    """

    def resolve(self, kind, value, implicit):
        # A leading-zero numeral such as `010` is not a 1.2 core int, and it
        # is not a float either. PyYAML's float pattern would still claim it,
        # so keep it as the string the author wrote.
        if kind is yaml.ScalarNode and implicit[0]:
            if isinstance(value, str) and re.fullmatch(r"[-+]?0[0-9]+", value):
                return "tag:yaml.org,2002:str"
        return super().resolve(kind, value, implicit)


# Replace the implicit resolvers wholesale: any 1.1 resolver that is not one
# of the three core scalar kinds (or a merge/`=`/`<<` key) is dropped.
OKFLoader.yaml_implicit_resolvers = {}


def _register(tag: str, regexp: re.Pattern[str], first: str) -> None:
    resolvers = OKFLoader.yaml_implicit_resolvers.setdefault(first, [])
    resolvers.append((tag, regexp))


for _first in ("~", "n", "N", ""):
    _register("tag:yaml.org,2002:null", _NULL_RE, _first)
for _first in ("t", "T", "f", "F"):
    _register("tag:yaml.org,2002:bool", _BOOL_RE, _first)
for _first in tuple("+-.0123456789"):
    _register("tag:yaml.org,2002:int", _INT_RE, _first)
    _register("tag:yaml.org,2002:float", _FLOAT_RE, _first)

OKFLoader.add_constructor("tag:yaml.org,2002:null", _construct_null)
OKFLoader.add_constructor("tag:yaml.org,2002:bool", _construct_bool)
OKFLoader.add_constructor("tag:yaml.org,2002:int", _construct_int)
OKFLoader.add_constructor("tag:yaml.org,2002:float", _construct_float)
