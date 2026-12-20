"""One self-contained HTML page showing what the agent did. No server, no scripts, no outside files."""
from html import escape

from .engine import Config
from .evaluate import passed, run
from .gate import changes

CSS = """
:root{color-scheme:light dark;--bg:#f7f7f4;--card:#fff;--ink:#1b1d1c;--soft:#5d6461;--line:#dcdfda;--ok:#176b43;--mid:#8a5a00;--bad:#a8322a}
@media(prefers-color-scheme:dark){:root{--bg:#131615;--card:#1b1f1d;--ink:#eceeea;--soft:#a3aba6;--line:#333a36;--ok:#6fce9b;--mid:#e3b15a;--bad:#f0908a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:960px;margin:auto;padding:32px 20px 64px}h1{font-size:30px;line-height:1.2;margin:0 0 4px}h2{font-size:20px;margin:40px 0 8px}
p{margin:4px 0 12px;max-width:68ch}.soft{color:var(--soft)}.note{border:1px solid var(--mid);border-radius:8px;padding:10px 14px;margin:20px 0}
.wrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:8px}table{border-collapse:collapse;width:100%}
th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line);vertical-align:top}tr:last-child td{border-bottom:0}
th{font-size:14px;color:var(--soft);font-weight:600}td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
.VERIFIED{color:var(--ok)}.DISPUTED{color:var(--mid)}.WRONG{color:var(--bad)}b{font-weight:650}
"""
NAMES = {"chunk_words": "Words per passage", "top_k": "Passages read", "exclude_superseded": "Ignore outdated documents",
         "refuse_below": "Refuse below confidence", "lexical_weight": "Keyword share of search", "prompt": "Instructions"}


def words(diff):
    def v(x):
        return {True: "on", False: "off"}.get(x, x) if isinstance(x, bool) else x
    return "; ".join(f"{NAMES[k]}: {v(a)} → {v(b)}" for k, (a, b) in diff.items()) or "No change"


def table(head, rows):
    """Cells are escaped unless they are (class, text) pairs, which are escaped too and then styled."""
    def cell(c):
        return f'<td><b class="{c[0]}">{escape(c[1])}</b></td>' if isinstance(c, tuple) else f'<td class="n">{escape(str(c))}</td>' \
            if len(str(c)) < 12 else f"<td>{escape(str(c))}</td>"
    return ('<div class="wrap"><table><tr>' + "".join(f"<th>{escape(h)}</th>" for h in head) + "</tr>"
            + "".join("<tr>" + "".join(map(cell, r)) + "</tr>" for r in rows) + "</table></div>")


def build(history, docs, sets, llm=None):
    version, cfg = history.current()
    base = history.versions()[0]
    tuning = run(docs, cfg, sets["tuning"], llm)
    out = [f"<h1>NegativeSpace</h1><p class=soft>Version {version} is live. "
           f"{len(docs)} documents, answers by {escape(llm.model) if llm else 'keyword search'}.</p>"]
    if not llm:
        out.append("<p class=note>Dry run with no AI model. These scores show that the loop works. They are not product results.</p>")

    rows = [["Tuning questions (the agent learns from these)", *ratio(run(docs, base, sets["tuning"], llm)), *ratio(tuning)],
            ["Gate questions (held back, decide what goes live)", *ratio(run(docs, base, sets["gate"], llm)),
             *ratio(run(docs, cfg, sets["gate"], llm))]]
    proof = [e for e in history.events if e["kind"] == "proof"]
    for e in proof[:1]:
        rows.append([f"Proof questions (version {e['version']}, first run)", f"{e['baseline']} of {e['questions']}",
                     f"{e['current']} of {e['questions']}"])
    out.append("<h2>Before and after</h2>" + table(["Questions", "Baseline", f"Version {version}"], rows))
    if not proof:
        out.append(f"<p class=soft>The {len(sets['proof'])} proof questions have not been used yet. "
                   "They are for one final check.</p>")

    tried = [e for e in history.events if e["kind"] == "change"]
    out.append("<h2>Every change tried</h2><p>Verified changes go live. Disputed and Wrong ones do not.</p>" + table(
        ["Change", "Proposed by", "Gate", "Fixed", "Broke", "Verdict"],
        [[words(e["changes"]), e["source"], f"{e['gate'][0]} → {e['gate'][1]} of {e['gate'][2]}", ", ".join(e["fixed"]) or "none",
          ", ".join(e["broke"]) or "none", (e["verdict"], e["verdict"].title())] for e in tried]))

    live = [e for e in history.events if e["kind"] == "baseline" or e.get("verdict") == "VERIFIED"]
    out.append("<h2>Versions</h2>" + table(["Version", "Live since (UTC)", "Change from baseline"], [
        [f"v{i}" + (" (live)" if i == version else ""), e["time"][:16].replace("T", " "),
         words(changes(base, Config(**e["config"])))] for i, e in enumerate(live)]))
    for e in history.events:
        if e["kind"] == "rollback":
            out.append(f"<p class=soft>Rolled back from v{e['from']} to v{e['to']} on {escape(e['time'][:16].replace('T', ' '))} UTC.</p>")

    out.append("<h2>Questions the documents cannot answer</h2><p>Add a source for these, or make sure the assistant refuses.</p>" + table(
        ["Question", "Assistant now"],
        [[q["question"], ("VERIFIED", "Refuses") if tuning[q["id"]]["refused"] else ("WRONG", "Answers anyway")]
         for q in sets["tuning"] if q["requires_refusal"]]))

    for e in [e for e in history.events if e["kind"] == "compare"][-1:]:
        out.append(f"<h2>Comparison with DSPy</h2><p>{'Proof questions.' if e['final'] else 'Rehearsal on tuning questions, not a result.'}</p>"
                   + table(["Setup", "Passed", "Model requests used to tune"],
                           [[n, f"{r['passed']} of {r['questions']}", "none" if r["tuning_calls"] is None else r["tuning_calls"]]
                            for n, r in e["rows"].items()]))
    return ('<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">'
            f"<title>NegativeSpace results</title><style>{CSS}</style><main>{''.join(out)}</main></html>")


def ratio(results):
    return [f"{passed(results)} of {len(results)}"]
