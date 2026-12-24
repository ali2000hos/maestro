#!/usr/bin/env python3
"""Route work units to UAO tiers T0-T4.

Implements the scoring formula and the override table in references/routing.md,
so routing many units is deterministic and costs no model tokens.

Input: a JSON file (or stdin with "-") holding a list of units:

  [
    {"id": "header", "C": 2, "U": 1, "R": 1, "D": 1, "K": 1, "V": 1},
    {"id": "run-tests", "deterministic": true, "R": 1},
    {"id": "api-contracts", "C": 7, "U": 6, "R": 7, "D": 8, "K": 6, "V": 6, "contract": true},
    {"id": "i18n-keys", "C": 2, "U": 2, "R": 2, "D": 2, "K": 1, "V": 2, "mechanical": true},
    {"id": "cart", "C": 5, "U": 4, "R": 4, "D": 5, "K": 4, "V": 3, "cheap_verify": true},
    {"id": "sync-job", "C": 5, "U": 4, "R": 5, "D": 5, "K": 5, "V": 5, "failed": 1}
  ]

All units require R. Scores are 1-10: C logic complexity, U uncertainty, R risk, D dependencies,
K specialized knowledge, V verification difficulty.

Optional flags per unit:
  deterministic  a reliable tool or script can finish it            -> T0
  contract       defines a shared contract or architecture          -> T4
  mechanical     bulk pattern-following work                        -> T1 before floors
  cheap_verify   a cheap deterministic check exists                 -> one tier lower
  failed         capability failures left after one focused retry   -> one tier higher each

Usage:
  python route.py units.json [--profile economy|turbo|balanced|production] [--json]
"""

import argparse
import json
import sys
from pathlib import Path

WEIGHTS = {"C": 0.25, "U": 0.15, "R": 0.25, "D": 0.10, "K": 0.15, "V": 0.10}
BOUNDARIES = (2.5, 5.0, 7.5)  # T1 | T2 | T3 | T4
BORDER = 0.3
EPS = 1e-9
EFFORT = {0: "none (tool)", 1: "low", 2: "low-medium", 3: "medium-high", 4: "high"}


def base_tier(score):
    for tier, limit in enumerate(BOUNDARIES, start=1):
        if score <= limit + EPS:
            return tier
    return 4


def qa_level(risk):
    if risk >= 9:
        return "critical: expert review + authorization"
    if risk >= 7:
        return "high: independent review + integration checks"
    if risk >= 4:
        return "medium: automated + focused review"
    return "low: automated checks"


def validate(unit):
    if not isinstance(unit, dict):
        raise ValueError("expected a JSON object")
    for key in ("deterministic", "contract", "mechanical", "cheap_verify"):
        if key in unit and type(unit[key]) is not bool:
            raise ValueError(f"{key} must be true or false")
    failed = unit.get("failed", 0)
    if type(failed) is not int or failed < 0:
        raise ValueError("failed must be a non-negative integer")

    tool = unit.get("deterministic", False)
    required = ("R",) if tool else WEIGHTS
    missing = [k for k in required if k not in unit]
    if missing:
        raise ValueError(f"missing score(s) {', '.join(missing)}")
    for key in WEIGHTS:
        if key in unit and (type(unit[key]) not in (int, float) or not 1 <= unit[key] <= 10):
            raise ValueError(f"{key} must be a number from 1 to 10")
    if tool and (unit.get("contract") or failed or any(unit.get(k, 0) >= 8 for k in "UKV")):
        raise ValueError("separate tool execution from judgment or escalation, then re-score")


def route(unit, profile):
    validate(unit)
    uid = unit.get("id", "?")
    reasons = []
    risk = unit["R"]

    if unit.get("deterministic"):
        if risk >= 8:
            reasons.append("deterministic, but R>=8: authorization before running")
        else:
            reasons.append("deterministic")
        return {"id": uid, "score": None, "base": 0, "tier": 0, "effort": EFFORT[0],
                "qa": qa_level(risk), "reasons": reasons}

    score = round(sum(unit[k] * w for k, w in WEIGHTS.items()), 2)
    base = base_tier(score)
    tier = base

    # 2-3: profile shifts for borderline scores
    if profile == "economy" and risk < 6:
        for t, limit in enumerate(BOUNDARIES, start=1):
            if limit + EPS < score <= limit + BORDER + EPS and tier == t + 1:
                tier = t
                reasons.append(f"economy: within {BORDER} above {limit}, R<6 -> down")
    if profile == "production":
        for t, limit in enumerate(BOUNDARIES, start=1):
            if limit - BORDER - EPS <= score <= limit + EPS and tier == t:
                tier = t + 1
                reasons.append(f"production: within {BORDER} below {limit} -> up")
                break

    # 4: mechanical bulk work
    if unit.get("mechanical") and unit["C"] <= 3 and risk <= 6 and tier > 1:
        tier = 1
        reasons.append("mechanical bulk (C<=3, R<=6) -> T1")

    # 5: cheap deterministic verification
    if unit.get("cheap_verify") and risk <= 4 and profile != "production" and tier > 1:
        tier -= 1
        reasons.append("cheap deterministic check, R<=4 -> one tier lower")

    # 6: hidden difficulty floors
    high = [k for k in ("U", "K", "V") if unit[k] >= 8]
    if high and tier < 3:
        tier = 3
        reasons.append(f"{'/'.join(high)}>=8 -> at least T3")
    if unit["U"] >= 8:
        reasons.append("U>=8: resolve the ambiguity, then re-score")

    # 7-8: risk floors
    if risk >= 9:
        if tier < 4:
            tier = 4
        reasons.append("R>=9 -> T4 + user authorization before consequential actions")
    elif risk >= 8:
        if tier < 3:
            tier = 3
        reasons.append("R>=8 -> at least T3 + independent review")

    # 9: shared contract or architecture
    if unit.get("contract") and tier < 4:
        tier = 4
        reasons.append("shared contract/architecture -> T4")

    # 10: escalation after capability failures
    failed = unit.get("failed", 0)
    if failed > 0 and tier < 4:
        new = min(4, tier + failed)
        reasons.append(f"{failed} capability failure(s) -> T{new}")
        tier = new

    tier = max(1, min(4, tier))
    return {"id": uid, "score": score, "base": base, "tier": tier, "effort": EFFORT[tier],
            "qa": qa_level(risk), "reasons": reasons}


def main():
    parser = argparse.ArgumentParser(description="Route work units to UAO tiers T0-T4.")
    parser.add_argument("units", help="JSON file with a list of units, or - for stdin")
    parser.add_argument("--profile", default="balanced",
                        choices=["economy", "turbo", "balanced", "production"])
    parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = parser.parse_args()

    try:
        raw = sys.stdin.read() if args.units == "-" else Path(args.units).read_text(encoding="utf-8")
        units = json.loads(raw)
        if not isinstance(units, list):
            raise ValueError("input must be a JSON list of units")
        rows = []
        for index, unit in enumerate(units):
            try:
                rows.append(route(unit, args.profile))
            except ValueError as err:
                label = unit.get("id", "?") if isinstance(unit, dict) else "?"
                raise ValueError(f"units[{index}] ({label!r}): {err}") from err
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"profile": args.profile, "units": rows}, indent=2))
        return 0

    width = max([len(str(r["id"])) for r in rows] + [4])
    print(f"profile: {args.profile}")
    print(f"{'unit'.ljust(width)}  score  base  tier  effort       qa / reasons")
    for r in rows:
        score = "  -  " if r["score"] is None else f"{r['score']:5.2f}"
        notes = "; ".join([r["qa"]] + r["reasons"])
        print(f"{str(r['id']).ljust(width)}  {score}  T{r['base']}    T{r['tier']}    "
              f"{r['effort'].ljust(11)}  {notes}")
    print()
    for t in range(5):
        ids = [str(r["id"]) for r in rows if r["tier"] == t]
        if ids:
            print(f"T{t} ({len(ids)}): {', '.join(ids)}")
    if args.profile == "turbo":
        print("\nturbo: among sufficient models prefer the faster one; add workers where it cuts latency.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # output piped to head or a closed reader
        sys.stderr.close()
        sys.exit(0)
