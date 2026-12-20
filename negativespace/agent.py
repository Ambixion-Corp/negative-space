"""The loop: test, diagnose, propose, try on tuning questions, gate on held-back questions, keep or discard."""
from collections import Counter
from dataclasses import replace

from .engine import Config
from .evaluate import passed, run
from .gate import changes, judge_change


def proposals(cfg, why, gemini):
    """Settings to try for each kind of failure, most common failure first."""
    smaller, bigger = replace(cfg, chunk_words=max(30, cfg.chunk_words // 2)), replace(cfg, chunk_words=min(300, cfg.chunk_words * 2))
    more = replace(cfg, top_k=min(10, cfg.top_k + 2))
    both = replace(smaller, top_k=more.top_k)
    levels = (0.5, 0.6, 0.7) if gemini else (0.2, 0.3, 0.4, 0.5)
    refuse = [replace(cfg, refuse_below=x) for x in levels]
    grounded = [replace(cfg, prompt="grounded")] if gemini else []
    weights = [replace(cfg, lexical_weight=w) for w in (0.2, 0.8)] if gemini else []
    book = {
        "OUTDATED_SOURCE": [replace(cfg, exclude_superseded=True)],
        "MISSING_KNOWLEDGE": grounded + refuse,
        "OVER_REFUSAL": [replace(cfg, refuse_below=max(0.0, round(cfg.refuse_below - 0.1, 2)))],
        "RETRIEVAL_MISS": [more, both] + weights,
        "RANKING_BURIED": [more, both] + weights,
        "CONTEXT_CUT": [both, smaller, bigger, more],
        "MODEL_IGNORED_CONTEXT": grounded,
    }
    out = []
    for reason, _ in why.most_common():
        out += [c for c in book[reason] if c != cfg and c not in out]
    return out


def gate(history, docs, sets, cfg, new, llm, source, tuning=None):
    """Put one change through the gate and record it, whatever the verdict."""
    before, after = run(docs, cfg, sets["gate"], llm), run(docs, new, sets["gate"], llm)
    v = judge_change(before, after)
    return history.add("change", source=source, changes=changes(cfg, new), config=vars(new), tuning=tuning,
                       gate=[passed(before), passed(after), len(before)],
                       check_by_hand=[i for i, r in after.items() if r["pass"] != r["facts"]] if llm else [], **v)


def best_option(docs, cfg, sets, llm, now, skip=()):
    """(tuning score, config) of the proposal that helps the tuning questions most, or None."""
    why = Counter(r["why"] for r in now.values() if not r["pass"])
    options = [(passed(run(docs, c, sets["tuning"], llm)), c)
               for c in proposals(cfg, why, bool(llm)) if str(vars(c)) not in skip]
    options = [o for o in options if o[0] > passed(now)]
    return max(options, key=lambda o: o[0]) if options else None


def tune_without_gate(docs, sets, llm=None, max_rounds=8):
    """The same search with the gate removed. Only used to show what the gate is worth."""
    cfg = Config()
    for _ in range(max_rounds):
        found = best_option(docs, cfg, sets, llm, run(docs, cfg, sets["tuning"], llm))
        if not found:
            break
        cfg = found[1]
    return cfg


def tune(history, docs, sets, llm=None, max_rounds=8, say=print):
    history.check()
    if history.current() is None:
        base = Config()
        history.add("baseline", config=vars(base), mode=llm.model if llm else "offline")
    tried = {str(e["config"]) for e in history.events if e["kind"] == "change"}
    for _ in range(max_rounds):
        version, cfg = history.current()
        now = run(docs, cfg, sets["tuning"], llm)
        why = Counter(r["why"] for r in now.values() if not r["pass"])
        say(f"v{version}: {passed(now)}/{len(now)} tuning questions pass. Failures: {dict(why) or 'none'}")
        found = best_option(docs, cfg, sets, llm, now, tried)
        if not found:
            say("No untried change improves the tuning questions. Stopping.")
            return
        score, best = found
        tried.add(str(vars(best)))
        e = gate(history, docs, sets, cfg, best, llm, "agent", [passed(now), score, len(now)])
        say(describe(e))


def describe(e):
    what = ", ".join(f"{k} {a} -> {b}" for k, (a, b) in e["changes"].items()) or "no change"
    b, a, n = e["gate"]
    return (f"  {e['verdict']}: {what} | gate {b}/{n} -> {a}/{n}, fixed {len(e['fixed'])}, "
            f"broke {len(e['broke'])}, p={e['p_value']}")
