import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from negativespace import agent
from negativespace.engine import CORPORA, ROOT, Assistant, Config, load_docs
from negativespace.evaluate import grade, has_facts, load_questions, run, score
from negativespace.gemini import Gemini
from negativespace.page import build
from negativespace.gate import History, judge_change


def results(**kw):
    return {k: {"pass": v} for k, v in kw.items()}


class FakeLLM:
    """Stands in for Gemini so the wiring is tested without a key. Never used for reported numbers."""
    model = "fake"

    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def embed(self, texts):
        return [[1.0, float(len(t) % 7)] for t in texts]

    def ask(self, prompt, schema):
        self.prompts.append(prompt)
        return self.reply


class Gate(unittest.TestCase):
    def test_verdicts(self):
        base = results(a=True, b=False, c=False)
        for after, want in [
            (results(a=True, b=True, c=False), "VERIFIED"),
            (results(a=False, b=True, c=True), "DISPUTED"),   # net gain, but broke something
            (results(a=False, b=True, c=False), "WRONG"),     # even trade
            (results(a=False, b=False, c=False), "WRONG"),
            (base, "DISPUTED"),                               # no evidence either way
        ]:
            self.assertEqual(judge_change(base, after)["verdict"], want)

    def test_needs_same_questions(self):
        with self.assertRaises(ValueError):
            judge_change(results(a=True), results(b=True))


class Data(unittest.TestCase):
    def test_split_never_overlaps(self):
        s = {k: {q["id"] for q in v} for k, v in load_questions().items()}
        self.assertEqual([len(s[k]) for k in ("tuning", "gate", "proof")], [25, 13, 12])
        self.assertEqual(len(s["tuning"] | s["gate"] | s["proof"]), 50)
        self.assertTrue(all(int(i[1:]) <= 25 for i in s["tuning"]))

    def test_arabic_set_uses_tuning_questions_only(self):
        ids = set(json.loads((ROOT / "data/arabic_10q.json").read_text(encoding="utf-8"))["questions"])
        self.assertEqual(len(ids), 10)
        self.assertTrue(ids <= {q["id"] for q in load_questions()["tuning"]})

    def test_uae_corpus(self):
        docs = load_docs(ROOT / CORPORA["uae"][0])
        sets = load_questions(ROOT / CORPORA["uae"][1])
        s = {k: {q["id"] for q in v} for k, v in sets.items()}
        self.assertEqual([len(s[k]) for k in ("tuning", "gate", "proof")], [25, 13, 12])
        self.assertEqual(len(s["tuning"] | s["gate"] | s["proof"]), 50)
        by_id = {d["doc_id"]: d for d in docs}
        self.assertEqual(sum(d["status"] == "SUPERSEDED" for d in docs), 1)
        for q in [q for v in sets.values() for q in v]:
            self.assertTrue(q["source"], q["id"])
            self.assertTrue(set(q["required_doc_ids"] + q["forbidden_doc_ids"]) <= set(by_id), q["id"])
            self.assertEqual(q["requires_refusal"], not q["required_doc_ids"], q["id"])
            text = " ".join(s["text"] for i in q["required_doc_ids"] for s in by_id[i]["sections"])
            self.assertTrue(has_facts(text, q["required_facts"]), q["id"])

    def test_uae_tune_runs_offline(self):
        docs, sets = load_docs(ROOT / CORPORA["uae"][0]), load_questions(ROOT / CORPORA["uae"][1])
        with tempfile.TemporaryDirectory() as t:
            h = History(Path(t) / "h.jsonl")
            agent.tune(h, docs, sets, say=lambda _: None)
            self.assertIsNotNone(h.current())

    def test_facts(self):
        self.assertTrue(has_facts("within seventy-two (72) hours", ["72 hours"]))
        self.assertFalse(has_facts("a fine of 250 Crore", ["50 Crore"]))
        self.assertTrue(has_facts("Rs. 5 Crore", ["5 Crore"]))
        self.assertTrue(has_facts("within 72 hours.", ["72 hours"]))


class Loop(unittest.TestCase):
    def test_old_documents_fail_even_when_facts_match(self):
        q = {"requires_refusal": False, "forbidden_doc_ids": ["OLD"], "required_facts": ["72 hours"]}
        a = {"refused": False, "cited": [{"doc_id": "OLD"}], "text": "72 hours"}
        self.assertFalse(grade(q, a))

    def test_refusal_in_words_is_judged(self):
        q = {"id": "X1", "question": "What is the fine?", "reference_answer": "Not in the connected sources.",
             "requires_refusal": True, "forbidden_doc_ids": ["OLD"], "required_facts": [], "required_doc_ids": []}
        words = {"refused": False, "cited": [{"doc_id": "NEW", "text": "Fines are set elsewhere."}],
                 "text": "The documents do not state the fine."}
        flag = {**words, "refused": True}
        old = {**words, "cited": [{"doc_id": "OLD", "text": "Old text."}]}
        invented = {**words, "text": "The documents do not state it, but the fine is 5,000."}
        missing = {"says_missing": True, "gives_answer": False}
        made_up = {"says_missing": True, "gives_answer": True}
        vague = {"says_missing": False, "gives_answer": False}
        for name, a, reply, want, asked in [
            ("clear words, no flag", words, missing, True, 1),
            ("made-up figure", invented, made_up, False, 1),
            ("vague answer", words, vague, False, 1),
            ("flag set", flag, made_up, True, 0),       # the flag settles it, the judge is not asked
            ("superseded source", old, missing, False, 0),
        ]:
            with self.subTest(name):
                llm = FakeLLM(reply)
                self.assertIs(grade(q, a, llm), want)
                self.assertEqual(len(llm.prompts), asked)
                # The gaps list and results page read "refused", so it must follow the same decision.
                r = score(lambda _: a, [q], FakeLLM(reply))["X1"]
                self.assertEqual((r["pass"], r["refused"]), (want, want))
        self.assertFalse(grade(q, words))  # offline there is no judge, so only the flag counts
        self.assertTrue(grade(q, flag))
        self.assertFalse(grade({**q, "requires_refusal": False}, flag, FakeLLM(missing)))  # wrong refusal

    def test_agent_never_tunes_on_held_back_questions(self):
        docs, sets = load_docs(), load_questions()
        seen = []
        real = agent.run
        agent.run = lambda d, c, qs, llm=None: seen.append({q["id"] for q in qs}) or real(d, c, qs, llm)
        try:
            with tempfile.TemporaryDirectory() as t:
                h = History(Path(t) / "h.jsonl")
                agent.tune(h, docs, sets, say=lambda _: None)
        finally:
            agent.run = real
        proof = {q["id"] for q in sets["proof"]}
        self.assertFalse(any(s & proof for s in seen))
        gate_runs = sum(s == {q["id"] for q in sets["gate"]} for s in seen)
        self.assertEqual(gate_runs, 2 * sum(e["kind"] == "change" for e in h.events))

    def test_only_verified_goes_live_and_rollback_works(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "h.jsonl"
            h = History(path)
            h.add("baseline", config=vars(Config()))
            h.add("change", config=vars(Config(top_k=1)), verdict="WRONG")
            self.assertEqual(h.current(), (0, Config()))
            h.add("change", config=vars(Config(top_k=5)), verdict="VERIFIED")
            self.assertEqual(h.current(), (1, Config(top_k=5)))
            h.add("rollback", to=0)
            self.assertEqual(History(path).current(), (0, Config()))
            h.add("change", config=vars(Config(top_k=7)), verdict="VERIFIED")
            self.assertEqual(h.current(), (2, Config(top_k=7)))
            path.write_text(path.read_text().replace("WRONG", "VERIFIED"))
            with self.assertRaises(SystemExit):
                History(path).check()

    def test_gemini_path_wiring(self):
        llm = FakeLLM({"answer": "x", "refused": False, "citations": [1, 99]})
        a = Assistant(load_docs(), Config(prompt="grounded"), llm).answer("What is the breach deadline?")
        self.assertEqual(a["cited"], a["used"][:1])  # the made-up citation 99 is dropped
        self.assertIn("Never guess", llm.prompts[0])
        self.assertTrue(agent.proposals(Config(), Counter({"MISSING_KNOWLEDGE": 1}), True))

    def test_gemini_verdict_is_logged_next_to_the_text_match(self):
        llm = FakeLLM({"answer": "x", "refused": False, "citations": [1], "correct": True, "grounded": True})
        q = load_questions()["tuning"][5]
        r = run(load_docs(), Config(exclude_superseded=True), [q], llm)[q["id"]]
        self.assertEqual((r["pass"], r["facts"]), (True, False))
        self.assertIn("Outdated or false claims", llm.prompts[-1])

    def test_call_limit_stops_before_the_network(self):
        with tempfile.TemporaryDirectory() as t:
            g = Gemini.__new__(Gemini)
            g.key, g.model, g.cache, g.last, g.gap, g.left, g.asked = "k", "m", Path(t), 0, 0, 0, 0
            with self.assertRaises(SystemExit):
                g.ask("hi", {})

    def test_page_escapes_text_and_shows_every_change(self):
        docs, sets = load_docs(), load_questions()
        sets["tuning"][21] = {**sets["tuning"][21], "question": "<script>alert(1)</script>"}
        with tempfile.TemporaryDirectory() as t:
            h = History(Path(t) / "h.jsonl")
            agent.tune(h, docs, sets, say=lambda _: None)
            html = build(h, docs, sets)
        self.assertNotIn("<script>", html)
        for e in h.events:
            if e["kind"] == "change":
                self.assertIn(e["verdict"].title(), html)
        self.assertIn("not product results", html)

    def test_run_is_repeatable(self):
        docs, qs = load_docs(), load_questions()["tuning"]
        self.assertEqual(run(docs, Config(), qs), run(docs, Config(), qs))


if __name__ == "__main__":
    unittest.main()
