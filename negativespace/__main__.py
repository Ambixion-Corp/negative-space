import argparse
import json
from dataclasses import replace

from . import agent
from .engine import CORPORA, ROOT, Assistant, Config, load_docs
from .evaluate import load_questions, passed, run
from .gate import History


def setting(text):
    key, _, value = text.partition("=")
    kind = type(getattr(Config(), key, None))
    if key not in Config.__dataclass_fields__:
        raise argparse.ArgumentTypeError(f"unknown setting {key!r}")
    if kind is bool:
        if value not in ("true", "false"):
            raise argparse.ArgumentTypeError(f"{key} must be true or false")
        return key, value == "true"
    try:
        return key, kind(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{key} needs a {kind.__name__}")


def main():
    p = argparse.ArgumentParser(prog="negativespace")
    p.add_argument("--gemini", action="store_true", help="use Gemini; default is offline keyword search")
    p.add_argument("--corpus", choices=sorted(CORPORA), default="india", help="which documents and questions to use")
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("tune", help="run the agent loop")
    s.add_parser("try", help="put your own change through the gate").add_argument("set", nargs="+", type=setting)
    s.add_parser("history", help="show every change and its verdict")
    s.add_parser("rollback", help="go back to an earlier version").add_argument("version", type=int)
    s.add_parser("gaps", help="list tuning questions the documents cannot answer")
    s.add_parser("ask").add_argument("question")
    s.add_parser("web", help="search the web, read up to 5 sites and compare them (needs --gemini)").add_argument("question")
    s.add_parser("proof", help="baseline vs current on the untouched questions").add_argument("--again", action="store_true")
    s.add_parser("arabic", help="same questions in English and Arabic (needs --gemini)")
    s.add_parser("page", help="write a results page you can open in a browser")
    c = s.add_parser("compare", help="DSPy against ours (needs --gemini and DSPy)")
    c.add_argument("--final", action="store_true", help="use the proof questions; without this it is a rehearsal")
    c.add_argument("--again", action="store_true")
    a = p.parse_args()

    if a.cmd == "arabic" and a.corpus != "india":
        p.error("the Arabic check uses the India questions; run it without --corpus")
    if a.cmd == "arabic" and not a.gemini:
        p.error("the Arabic check needs --gemini: offline keyword search cannot match Arabic to English text")
    if a.cmd == "compare":
        if not a.gemini:
            p.error("the DSPy comparison needs --gemini: without a model there is nothing for DSPy to tune")
        try:
            from .compare import compare
        except ImportError:
            p.error("DSPy is not installed. Add --with dspy==3.5.1 --with optuna to the uv command")
    if a.cmd == "web" and not a.gemini:
        p.error("web search needs --gemini to read and compare the pages")
    llm = None
    if a.gemini and a.cmd not in ("history", "rollback"):
        from .gemini import Gemini
        llm = Gemini()
    if a.cmd == "web":
        from .web import ask_web, report, save
        result = ask_web(a.question, llm)
        print(f"{report(result)}\n\nSaved: {save(result)}")
        return
    docs_file, questions_file = CORPORA[a.corpus]
    docs, sets = load_docs(ROOT / docs_file), load_questions(ROOT / questions_file)
    mode = "gemini" if a.gemini else "offline"
    # The India runs keep their original folder so existing histories stay valid.
    h = History(ROOT / "runs" / (mode if a.corpus == "india" else f"{mode}-{a.corpus}") / "history.jsonl")
    h.check()
    if a.cmd == "tune":
        return agent.tune(h, docs, sets, llm)
    if h.current() is None:
        p.error("nothing here yet, run tune first")
    version, cfg = h.current()

    if a.cmd == "try":
        try:
            new = replace(cfg, **dict(a.set))
        except ValueError as e:
            p.error(str(e))
        print(agent.describe(agent.gate(h, docs, sets, cfg, new, llm, "person")))
    elif a.cmd == "history":
        for e in h.events:
            line = agent.describe(e).strip() if e["kind"] == "change" else json.dumps(
                {k: v for k, v in e.items() if k not in ("n", "time", "kind", "prev", "hash")})
            print(f"#{e['n']} {e['time']} {e['kind']}: {line}")
        print(f"Live now: v{version} {vars(cfg)}")
    elif a.cmd == "rollback":
        if not 0 <= a.version < len(h.versions()):
            p.error(f"choose a version from 0 to {len(h.versions()) - 1}")
        h.add("rollback", **{"from": version, "to": a.version})
        print(f"Live now: v{a.version}")
    elif a.cmd == "gaps":
        r = run(docs, cfg, sets["tuning"], llm)
        for q in sets["tuning"]:
            refused = r[q["id"]]["refused"]
            if q["requires_refusal"]:
                print(f"- GAP {q['id']} {q['question']}\n    live assistant: {'refuses, correct' if refused else 'ANSWERS ANYWAY, unsafe'}")
            elif refused:
                print(f"- WRONG REFUSAL {q['id']} {q['question']}\n    the documents do cover this")
    elif a.cmd == "ask":
        r = Assistant(docs, cfg, llm).answer(a.question)
        print(r["text"])
        for line in dict.fromkeys(f"  source: {c['doc_id']} {c['section']} ({c['status']})" for c in r["cited"]):
            print(line)
    elif a.cmd == "proof":
        if any(e["kind"] == "proof" for e in h.events) and not a.again:
            p.error("proof was already run; repeating it weakens the result. Use --again to do it anyway (it is logged)")
        before, after = run(docs, h.versions()[0], sets["proof"], llm), run(docs, cfg, sets["proof"], llm)
        h.add("proof", version=version, baseline=passed(before), current=passed(after), questions=len(after))
        print(f"Proof questions: baseline {passed(before)}/{len(before)}, v{version} {passed(after)}/{len(after)}")
    elif a.cmd == "page":
        from .page import build
        file = h.path.with_name("report.html")
        file.write_text(build(h, docs, sets, llm), encoding="utf-8")
        print(file)
    elif a.cmd == "compare":
        if a.final and not a.again and any(e["kind"] == "compare" and e["final"] for e in h.events):
            p.error("the final comparison was already run. Use --again to repeat it anyway (it is logged)")
        rows = compare(docs, sets, cfg, sets["proof" if a.final else "tuning"], llm)
        h.add("compare", final=a.final, version=version, rows=rows)
        if not a.final:
            print("Rehearsal on tuning questions. Do not quote these numbers.")
    elif a.cmd == "arabic":
        pairs = json.loads((ROOT / "data/arabic_10q.json").read_text(encoding="utf-8"))["questions"]
        english = [q for q in sets["tuning"] if q["id"] in pairs]
        arabic = [{**q, "question": pairs[q["id"]]} for q in english]
        e, r = run(docs, cfg, english, llm), run(docs, cfg, arabic, llm)
        for i in e:
            print(f"{i}: English {'pass' if e[i]['pass'] else 'FAIL'}, Arabic {'pass' if r[i]['pass'] else 'FAIL'}")
        h.add("arabic", version=version, english=passed(e), arabic=passed(r), questions=len(e))
        print(f"English {passed(e)}/{len(e)}, Arabic {passed(r)}/{len(r)}")


main()
