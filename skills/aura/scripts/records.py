"""Portable, auditable brand decisions. Python 3.10+, standard library."""

from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path

FORMAT = "aura/1"
KEY = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
TOKEN = rf"{KEY}(?:\.{KEY})*"
TYPES = ("color", "dimension", "duration", "number", "fontWeight", "fontFamily")
GENERIC = {
    "serif",
    "sans-serif",
    "monospace",
    "system-ui",
    "cursive",
    "fantasy",
    "ui-serif",
    "ui-sans-serif",
    "ui-monospace",
    "ui-rounded",
    "math",
    "emoji",
    "fangsong",
}
THRESHOLDS = {"text": 4.5, "large": 3.0, "graphic": 3.0}
ORIGINS = {"published", "supplied", "observed", "inferred", "proposed"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def key(value, path, rule=KEY):
    require(
        isinstance(value, str) and re.fullmatch(rule, value),
        f"{path}: invalid identifier {value!r}",
    )
    return value


def fields(obj, path, required=(), optional=()):
    require(isinstance(obj, dict), f"{path}: expected an object")
    missing = set(required) - obj.keys()
    extra = obj.keys() - set(required) - set(optional)
    require(not missing, f"{path}: missing {sorted(missing)}")
    require(not extra, f"{path}: unrecognized {sorted(extra)}")


def as_date(value, path):
    require(
        nonempty(value) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value),
        f"{path}: expected YYYY-MM-DD",
    )
    date.fromisoformat(value)


def unique(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, f"duplicate key {k!r}")
        obj[k] = v
    return obj


def read(path):
    def invalid(value):
        raise ValueError(f"nonfinite number {value}")

    return json.loads(
        Path(path).read_text(encoding="utf-8"),
        object_pairs_hook=unique,
        parse_constant=invalid,
    )


def dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for buf in iter(lambda: stream.read(1048576), b""):
            h.update(buf)
    return h.hexdigest()


def parse_color(value):
    require(
        isinstance(value, str) and re.fullmatch("#[0-9A-Fa-f]{6}", value),
        f"expected opaque sRGB #RRGGBB, got {value!r}",
    )
    return [int(value[i : i + 2], 16) / 255 for i in (1, 3, 5)]


def luminance(value):
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return sum(
        a * linear(b) for a, b in zip((0.2126, 0.7152, 0.0722), parse_color(value))
    )


def contrast(fg, bg, role="text"):
    require(
        isinstance(role, str) and role in THRESHOLDS, f"unknown contrast role {role!r}"
    )
    lo, hi = sorted((luminance(fg), luminance(bg)))
    ratio = (hi + 0.05) / (lo + 0.05)
    return {
        "foreground": fg,
        "background": bg,
        "role": role,
        "ratio": ratio,
        "threshold": THRESHOLDS[role],
        "pass": ratio >= THRESHOLDS[role],
    }


def number(value):
    return type(value) in (int, float) and abs(value) < 1e20 and math.isfinite(value)


def alias(value):
    match = (
        re.fullmatch(r"\{(" + TOKEN + r")\}", value) if isinstance(value, str) else None
    )
    return match.group(1) if match else None


def typed(kind, value, path, allow_alias=True):
    require(kind in TYPES, f"{path}: unsupported type {kind!r}")
    if allow_alias and alias(value):
        return
    if kind == "color":
        parse_color(value)
    elif kind in ("duration", "dimension"):
        fields(value, path, ("value", "unit"))
        require(number(value["value"]), f"{path}: expected a finite numeric value")
        if kind == "duration":
            require(
                value["unit"] in ("ms", "s") and value["value"] >= 0,
                f"{path}: duration must be nonnegative ms or s",
            )
        else:
            require(
                value["unit"] in ("px", "rem"), f"{path}: dimension needs px or rem"
            )
    elif kind == "fontWeight":
        require(
            number(value) and 1 <= value <= 1000, f"{path}: expected a weight of 1–1000"
        )
    elif kind == "fontFamily":
        names = value if isinstance(value, list) else [value]
        require(
            names
            and all(
                nonempty(n) and not re.search(r'[{}\x00-\x1f\x7f;"\\<>]', n)
                for n in names
            ),
            f"{path}: expected a font name or list of names",
        )
    else:
        require(number(value), f"{path}: expected a finite number")


def css_name(name):
    return "--" + name.replace(".", "-")


def css_value(kind, value):
    if alias(value):
        return "var(" + css_name(alias(value)) + ")"
    if kind in ("dimension", "duration"):
        return f"{value['value']}{value['unit']}"
    if kind == "fontFamily":
        fonts = value if isinstance(value, list) else [value]
        return ", ".join(
            n if n in GENERIC else json.dumps(n, ensure_ascii=False) for n in fonts
        )
    return str(value)


def token_value(kind, value):
    if kind == "color" and not alias(value):
        return {
            "colorSpace": "srgb",
            "components": parse_color(value),
            "alpha": 1,
            "hex": value.lower(),
        }
    return value


def new_record(brand, slug):
    return {
        "format": FORMAT,
        "id": slug,
        "name": brand,
        "edition": "1",
        "brief": {
            "audience": "",
            "encounter": "",
            "promise": "",
            "proof": "",
            "constraints": [],
            "avoid": [],
            "applications": [],
            "questions": [],
        },
        "sources": {},
        "decisions": [],
        "tokens": {},
        "pairs": [],
        "assets": {},
    }


class Brand:
    def __init__(self, data):
        self.data = data
        fields(
            data,
            "brand",
            (
                "format",
                "id",
                "name",
                "edition",
                "brief",
                "sources",
                "tokens",
                "decisions",
                "pairs",
                "assets",
            ),
        )
        require(data["format"] == FORMAT, f"expected {FORMAT}")
        self.slug = key(data["id"], "brand.id")
        for name in ("name", "edition"):
            require(nonempty(data[name]), f"brand.{name} needs text")
        self.name = data["name"]
        self.edition = data["edition"]
        b = data["brief"]
        text = ("audience", "encounter", "promise", "proof")
        lists = ("constraints", "avoid", "applications", "questions")
        fields(b, "brief", (), text + lists)
        for k, v in b.items():
            require(
                (
                    isinstance(v, str)
                    if k in text
                    else isinstance(v, list) and all(nonempty(i) for i in v)
                ),
                f"brief.{k}: wrong type",
            )
        self.sources = data["sources"]
        self.tokens = data["tokens"]
        self.assets = data["assets"]
        for name in ("sources", "tokens", "assets"):
            require(isinstance(data[name], dict), f"{name}: expected an object")
        for name in ("decisions", "pairs"):
            require(isinstance(data[name], list), f"{name}: expected a list")
        for name, src in self.sources.items():
            key(name, "sources")
            fields(src, name, ("kind", "locator", "date"), ("note",))
            require(
                src["kind"]
                in (
                    "owner",
                    "guide",
                    "website",
                    "asset",
                    "study",
                    "reference",
                    "hypothesis",
                ),
                f"{name}: unknown source kind",
            )
            require(
                nonempty(src["locator"]) and nonempty(src.get("note", "ok")),
                f"{name}: insufficient source detail",
            )
            as_date(src["date"], name)
        self.resolved = {}
        self.chains = {}
        self.validate_tokens()
        self.by_scope = {}
        self.validate_decisions()
        self.validate_pairs()
        for name, asset in self.assets.items():
            key(name, "assets")
            fields(asset, name, ("source", "usage", "sharing", "location"), ("sha256",))
            self.source(asset, name)
            require(
                asset["sharing"] in ("include", "link", "restricted"),
                f"{name}: invalid sharing",
            )
            if self.sources[asset["source"]]["kind"] == "reference":
                require(
                    asset["sharing"] != "include",
                    f"{name}: reference material is not subject artwork",
                )
            require(
                nonempty(asset["location"]) and nonempty(asset["usage"]),
                f"{name}: asset needs a location and usage",
            )
            if "sha256" in asset:
                key(asset["sha256"], name, r"[a-f0-9]{64}")
            if asset["sharing"] == "include":
                require(
                    "sha256" in asset, f"{name}: record a file digest before inclusion"
                )

    def source(self, item, name):
        ref = key(item["source"], name)
        require(ref in self.sources, f"{name}: absent source {ref}")
        return self.sources[ref]["kind"]

    def validate_tokens(self):
        names = {}
        for name, tok in self.tokens.items():
            key(name, "tokens", TOKEN)
            path = name.split(".")
            require(len(path) <= 16, f"{name}: name too deep")
            for end in range(1, len(path)):
                require(
                    ".".join(path[:end]) not in self.tokens,
                    f"{name}: a token cannot be a group",
                )
            css = css_name(name)
            require(
                css not in names, f"{name}: CSS name collision with {names.get(css)}"
            )
            names[css] = name
            fields(tok, name, ("type", "value", "origin", "source", "use"))
            src = self.source(tok, name)
            require(
                src != "reference", f"{name}: inspiration cannot define subject tokens"
            )
            require(nonempty(tok["use"]), f"{name}: missing role")
            origin = tok["origin"]
            require(nonempty(origin) and origin in ORIGINS, f"{name}: unknown origin")
            if origin == "published":
                require(src == "guide", f"{name}: published requires a guide")
            if origin == "observed":
                require(
                    src in ("website", "asset", "study", "guide"),
                    f"{name}: observation needs direct evidence",
                )
            if origin == "supplied":
                require(
                    src in ("owner", "asset", "guide"),
                    f"{name}: supplied values need an owner or material source",
                )
            typed(tok["type"], tok["value"], name)
        for name in self.tokens:
            path = []
            p = name
            while p:
                require(p not in path, f"alias cycle: {' → '.join(path + [p])}")
                require(p in self.tokens, f"{name}: absent target {p}")
                t = self.tokens[p]
                require(
                    t["type"] == self.tokens[name]["type"],
                    f"{name}: incompatible alias {p}",
                )
                path.append(p)
                p = alias(t["value"])
            self.chains[name] = path
            self.resolved[name] = t["value"]

    def validate_decisions(self):
        seen = set()
        for i, row in enumerate(self.data["decisions"]):
            fields(
                row,
                f"decisions[{i}]",
                ("id", "source", "scope", "state", "on", "note"),
                ("values",),
            )
            name = key(row["id"], "decision.id")
            require(name not in seen, f"duplicate decision {name}")
            seen.add(name)
            scope = key(row["scope"], name)
            src = self.source(row, name)
            as_date(row["on"], name)
            require(nonempty(row["note"]), f"{name}: state what was decided and why")
            state = row["state"]
            require(
                state in ("pending", "approved", "declined", "retired"),
                f"{name}: unknown state",
            )
            if state in ("approved", "declined"):
                require(
                    src == "owner", f"{name}: {state} needs a recorded owner decision"
                )
            values = row.get("values", {})
            require(isinstance(values, dict), f"{name}: expected values object")
            for token, snapshot in values.items():
                key(token, name, TOKEN)
                fields(snapshot, name, ("type", "value"))
                typed(snapshot["type"], snapshot["value"], name)
                if state in ("approved", "pending"):
                    require(token in self.tokens, f"{name}: unknown token {token}")
                    t = self.tokens[token]
                    require(
                        t["type"] == snapshot["type"]
                        and t["value"] == snapshot["value"],
                        f"{name}: snapshot drift for {token}, preserve history and resolve the change",
                    )
                if state == "declined" and token in self.tokens:
                    t = self.tokens[token]
                    require(
                        t["value"] != snapshot["value"]
                        or t["type"] != snapshot["type"],
                        f"{name}: declined value still active for {token}",
                    )
                if state == "approved":
                    group = self.by_scope.setdefault(scope, {})
                    require(
                        token not in group, f"{token}: duplicate approval in {scope}"
                    )
                    group[token] = name

    def validate_pairs(self):
        seen = set()
        for pair in self.data["pairs"]:
            fields(pair, "pairs", ("id", "fg", "bg", "role", "use"))
            name = key(pair["id"], "pair.id")
            require(name not in seen, f"duplicate pair {name}")
            seen.add(name)
            require(nonempty(pair["use"]), f"{name}: missing usage")
            for label in ("fg", "bg"):
                p = key(pair[label], name, TOKEN)
                require(
                    p in self.tokens and self.tokens[p]["type"] == "color",
                    f"{name}: expected color token {p}",
                )
            require(
                nonempty(pair["role"]) and pair["role"] in THRESHOLDS,
                f"{name}: invalid contrast role",
            )

    def approved(self, scope):
        key(scope, "scope")
        allowed = {**self.by_scope.get("project", {}), **self.by_scope.get(scope, {})}
        incomplete = {
            n: [p for p in self.chains[n] if p not in allowed] for n in allowed
        }
        missing = {n: deps for n, deps in incomplete.items() if deps}
        require(
            not missing,
            f"approved alias depends on unapproved value in {scope}: {missing}",
        )
        return allowed

    def choose(self, mode, scope):
        require(mode in ("review", "approved"), "select review or approved")
        approvals = self.approved(scope)
        names = sorted(self.tokens if mode == "review" else approvals)
        require(names or mode == "review", f"no approved tokens for {scope}")
        return names, approvals

    def checks(self, names):
        checks = []
        for pair in self.data["pairs"]:
            if pair["fg"] in names and pair["bg"] in names:
                checks.append(
                    {
                        **pair,
                        **contrast(
                            self.resolved[pair["fg"]],
                            self.resolved[pair["bg"]],
                            pair["role"],
                        ),
                    }
                )
        return checks

    def verify_assets(self, folder):
        base = Path(folder).resolve(strict=True)
        for name, asset in self.assets.items():
            if asset["sharing"] != "include":
                continue
            incoming = Path(asset["location"])
            require(
                not incoming.is_absolute() and ".." not in incoming.parts,
                f"{name}: local path required",
            )
            p = base.joinpath(incoming).resolve(strict=True)
            require(
                p.is_relative_to(base) and p.is_file(),
                f"{name}: file outside brand folder or missing",
            )
            require(digest(p) == asset["sha256"], f"{name}: asset changed")

    def export(self, mode, scope):
        names, approved = self.choose(mode, scope)
        checks = self.checks(names)
        if mode == "approved":
            require(
                all(row["pass"] for row in checks),
                "failing declared color pair, run a review build first",
            )
        dtcg = {}
        css = [f"/* Aura {mode} | {self.slug} | {scope} */", ":root {"]
        for name in names:
            tok = self.tokens[name]
            parts = name.split(".")
            group = dtcg
            for part in parts[:-1]:
                group = group.setdefault(part, {})
            kind = tok["type"]
            value = tok["value"]
            group[parts[-1]] = {
                "$type": kind,
                "$value": token_value(kind, value),
                "$description": tok["use"],
            }
            css.append(f"  {css_name(name)}: {css_value(kind, value)};")
        css.append("}")
        report = {
            "id": self.slug,
            "edition": self.edition,
            "scope": scope,
            "mode": mode,
            "values": {
                n: {
                    "effective": self.resolved[n],
                    "origin": self.tokens[n]["origin"],
                    "approval": approved.get(n),
                    "via": self.chains[n],
                }
                for n in names
            },
            "pairs": checks,
            "excludedTokenCount": len(self.tokens) - len(names),
            "excludedPairCount": len(self.data["pairs"]) - len(checks),
        }
        return dtcg, "\n".join(css) + "\n", report

    def audit(self, observations, scope):
        allowed = self.approved(scope)
        fields(observations, "audit", ("brand", "edition", "scope", "observations"))
        require(
            (observations["brand"], observations["edition"], observations["scope"])
            == (self.slug, self.edition, scope),
            "audit subject, edition or scope mismatch",
        )
        rows = observations["observations"]
        require(isinstance(rows, list) and rows, "need at least one observation")
        findings = []
        for row in rows:
            fields(row, "observation", ("token", "at", "value", "method"))
            token = key(row["token"], "observation.token", TOKEN)
            require(nonempty(row["at"]), "indicate a placement")
            require(
                row["method"] in ("computed", "source", "approximate"),
                "unknown observation method",
            )
            status = "unverified"
            reason = "no approved baseline"
            if token in allowed:
                kind = self.tokens[token]["type"]
                actual = row["value"]
                expected = self.resolved[token]
                if row["method"] == "approximate":
                    reason = "approximate evidence"
                else:
                    typed(kind, actual, token, allow_alias=False)
                    same = (
                        actual.upper() == expected.upper()
                        if kind == "color"
                        else actual == expected
                    )
                    status = "pass" if same else "deviation"
                    reason = (
                        "exact value match"
                        if same
                        else "inspect value or unit mismatch"
                    )
            findings.append(
                {
                    **row,
                    "decision": allowed.get(token),
                    "expected": self.resolved.get(token) if token in allowed else None,
                    "status": status,
                    "reason": reason,
                }
            )
        return {
            "brand": self.slug,
            "edition": self.edition,
            "scope": scope,
            "findings": findings,
            "notSampled": sorted(allowed.keys() - {row["token"] for row in rows}),
        }


def compare(a, b, scope):
    require(a.slug == b.slug, "cannot compare different identities")
    result = {
        "id": a.slug,
        "from": a.edition,
        "to": b.edition,
        "scope": scope,
        "tokens": {},
    }
    approvals = [brand.approved(scope) for brand in (a, b)]
    for n in sorted(a.tokens.keys() | b.tokens.keys()):
        old, new = [
            {
                "record": brand.tokens[n],
                "effective": brand.resolved[n],
                "approval": ap.get(n),
            }
            if n in brand.tokens
            else None
            for brand, ap in zip((a, b), approvals)
        ]
        if old != new:
            result["tokens"][n] = {"before": old, "after": new}
    result["sectionsChanged"] = [
        k
        for k in ("name", "brief", "sources", "decisions", "pairs", "assets")
        if a.data[k] != b.data[k]
    ]
    result["pairs"] = {"before": a.checks(a.tokens), "after": b.checks(b.tokens)}
    return result
