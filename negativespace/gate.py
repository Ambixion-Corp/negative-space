"""The ALM gate and the append-only version history."""
import hashlib
import json
from dataclasses import asdict
from datetime import datetime, timezone
from math import comb
from pathlib import Path

from .engine import Config


def judge_change(before, after):
    """Verified: something fixed, nothing broken. Wrong: broke at least as much as it fixed.
    Disputed: no change, or mixed with a net gain. Only Verified is ever deployed."""
    if before.keys() != after.keys():
        raise ValueError("both runs must cover the same questions")
    fixed = [i for i in before if after[i]["pass"] and not before[i]["pass"]]
    broke = [i for i in before if before[i]["pass"] and not after[i]["pass"]]
    if fixed and not broke:
        verdict = "VERIFIED"
    elif broke and len(broke) >= len(fixed):
        verdict = "WRONG"
    else:
        verdict = "DISPUTED"
    n = len(fixed) + len(broke)
    # Exact two-sided sign test: how easily chance alone gives a split this lopsided. Reported, not enforced.
    p = min(1.0, 2 * sum(comb(n, k) for k in range(min(len(fixed), len(broke)) + 1)) / 2 ** n) if n else 1.0
    return {"verdict": verdict, "fixed": fixed, "broke": broke, "p_value": round(p, 4)}


class History:
    """One JSON line per event. Lines are only ever added, so every decision stays auditable."""

    def __init__(self, path):
        self.path = Path(path)
        self.events = []
        if self.path.exists():
            self.events = [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines() if x.strip()]

    def add(self, kind, **data):
        prev = self.events[-1]["hash"] if self.events else ""
        e = {"n": len(self.events), "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "kind": kind, **data, "prev": prev}
        e["hash"] = digest(e)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
        self.events.append(e)
        return e

    def check(self):
        """Raise if a past line was edited or removed. This catches accidents, not a determined forger."""
        prev = ""
        for i, e in enumerate(self.events):
            body = {k: v for k, v in e.items() if k != "hash"}
            if e["n"] != i or e["prev"] != prev or e["hash"] != digest(body):
                raise SystemExit(f"{self.path}: history entry {i} was changed after it was written")
            prev = e["hash"]

    def versions(self):
        """Configs that have been live, by version number. v0 is the baseline."""
        live = [e for e in self.events if e["kind"] == "baseline" or e.get("verdict") == "VERIFIED"]
        return [Config(**e["config"]) for e in live]

    def current(self):
        """(version number, config) that is live now, or None before the first run."""
        now = None
        count = 0
        for e in self.events:
            if e["kind"] == "baseline" or e.get("verdict") == "VERIFIED":
                now, count = count, count + 1
            elif e["kind"] == "rollback":
                now = e["to"]
        return None if now is None else (now, self.versions()[now])


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def changes(old, new):
    a, b = asdict(old), asdict(new)
    return {k: [a[k], b[k]] for k in a if a[k] != b[k]}
