"""Needs DSPy: uv run --no-project --with dspy==3.5.1 --with optuna python -m unittest tests.test_compare"""
import json
import re
import unittest

try:
    import dspy  # noqa: F401
except ImportError:
    raise unittest.SkipTest("DSPy is not installed")

from negativespace.compare import compare
from negativespace.engine import Config, load_docs
from negativespace.evaluate import load_questions


class FakeGemini:
    """Canned replies. Proves the wiring only; its scores mean nothing."""
    model, asked = "fake", 0

    def __init__(self):
        self.seen = []

    def embed(self, texts):
        return [[1.0, float(len(t) % 7)] for t in texts]

    def ask(self, prompt, schema):
        self.asked += 1
        self.seen.append(prompt)
        return {"answer": "x", "refused": False, "citations": [1], "correct": True, "grounded": True,
                "says_missing": False, "gives_answer": True}

    def chat(self, system, turns, temperature):
        self.asked += 1
        self.seen.append(json.dumps([system, turns], ensure_ascii=False))
        wanted = re.findall(r"^<(\w+)>$", turns[-1][1].rpartition("Output format")[2], re.M)
        reply = {"refused": "False", "citations": "<item>\n1\n</item>\n<item>\n99\n</item>"}
        return "\n\n".join(f"<{w}>\n{reply.get(w, 'x')}\n</{w}>" for w in wanted if w != "item")


class Compare(unittest.TestCase):
    def setUp(self):
        self.docs, self.sets, self.llm = load_docs(), load_questions(), FakeGemini()
        self.small = dict(auto=None, num_candidates=2, num_trials=2, minibatch=False,
                          max_bootstrapped_demos=1, max_labeled_demos=1)

    def test_five_rows_and_no_leak_into_tuning(self):
        rows = compare(self.docs, self.sets, Config(exclude_superseded=True), self.sets["proof"], self.llm,
                       say=lambda _: None, **self.small)
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(r["questions"] == 12 for r in rows.values()))
        self.assertGreater(rows["DSPy on default settings"]["tuning_calls"], 25)
        # A proof question may only appear on its own, never in a prompt next to tuning questions.
        proof = [q["question"] for q in self.sets["proof"]]
        tuning = [q["question"] for q in self.sets["tuning"]]
        gate = [q["question"] for q in self.sets["gate"]]
        for p in self.llm.seen:
            self.assertFalse(any(q in p for q in gate))
            self.assertLessEqual(sum(q in p for q in proof), 1)
        self.assertTrue(any(any(q in p for q in tuning) for p in self.llm.seen))

    def test_a_broken_run_stops(self):
        def broken(*a):
            raise SystemExit("Call limit")
        self.llm.chat = broken
        with self.assertRaises(BaseException):
            compare(self.docs, self.sets, Config(), self.sets["proof"], self.llm, say=lambda _: None, **self.small)


if __name__ == "__main__":
    unittest.main()
