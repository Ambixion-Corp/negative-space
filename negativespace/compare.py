"""DSPy against NegativeSpace: same documents, model, search, questions and scoring."""
import dspy
from dspy import lm15

from .agent import tune_without_gate
from .engine import Assistant, Config, show
from .evaluate import grade, passed, run, score


class Engine:
    """Sends DSPy's calls through our Gemini client, so both sides share pacing, call limit and cache."""

    def __init__(self, llm):
        self.llm = llm

    def complete(self, request):
        system = request.system if isinstance(request.system, str) else "\n".join(
            p.text for p in request.system or ())
        turns = [("model" if m.role == "assistant" else "user", "".join(p.text for p in m.parts))
                 for m in request.messages]
        text = self.llm.chat(system, turns, request.config.temperature or 0)
        return lm15.Response(id=None, model=self.llm.model, message=lm15.Message.assistant(text),
                             finish_reason="stop", usage=lm15.Usage())


class Answer(dspy.Signature):
    """Answer the question using the passages."""
    passages: str = dspy.InputField()
    question: str = dspy.InputField()
    answer: str = dspy.OutputField()
    refused: bool = dspy.OutputField(desc="true if the passages do not contain the answer")
    citations: list[int] = dspy.OutputField(desc="numbers of the passages used")


class Program(dspy.Module):
    """Our search step with the answer step handed to DSPy."""

    def __init__(self, bot):
        super().__init__()
        self.write = dspy.Predict(Answer)
        self._bot = bot

    def forward(self, question):
        found = self._bot.context(question)
        used = found["used"]
        if found["confidence"] < self._bot.cfg.refuse_below:
            return dspy.Prediction(**found, refused=True, cited=[], text="No connected source covers this question.")
        r = self.write(passages=show(used), question=question)
        cited = [used[i - 1] for i in r.citations or [] if 1 <= i <= len(used)]
        return dspy.Prediction(**found, refused=bool(r.refused), cited=cited, text=r.answer or "")


def optimise(docs, cfg, questions, llm, **settings):
    """DSPy's MIPROv2 tunes the instructions and worked examples on the tuning questions only."""
    data = [dspy.Example(question=q["question"], q=q).with_inputs("question") for q in questions]

    def metric(example, prediction, trace=None):
        return grade(example.q, prediction.toDict(), llm)

    # max_errors=1: a broken run must stop, not score failures as wrong answers and make DSPy look bad.
    settings = {"auto": "light", **settings}
    compile_settings = {k: settings.pop(k) for k in ("num_trials", "minibatch") if k in settings}
    tuner = dspy.MIPROv2(metric=metric, num_threads=1, max_errors=1, seed=9, **settings)
    # Every tuning question is used both to build examples and to pick the winner, as our own loop does.
    return tuner.compile(Program(Assistant(docs, cfg, llm)), trainset=data, valset=data, **compile_settings)


def compare(docs, sets, live, questions, llm, say=print, **settings):
    """{row name: {"passed", "questions", "tuning_calls"}}"""
    lm = dspy.BaseLM(llm.model, temperature=0.0, cache=False, num_retries=0, engine=Engine(llm))
    rows = {}

    def add(name, results, calls=None):
        rows[name] = {"passed": passed(results), "questions": len(results), "tuning_calls": calls,
                      "failed": [i for i, r in results.items() if not r["pass"]]}
        say(f"{name}: {passed(results)}/{len(results)}")

    with dspy.context(lm=lm):
        add("Default settings", run(docs, Config(), questions, llm))
        for name, cfg in (("DSPy on default settings", Config()), ("DSPy on our settings", live)):
            before = llm.asked
            program = optimise(docs, cfg, sets["tuning"], llm, **settings)
            calls = llm.asked - before
            add(name, score(lambda q: program(question=q).toDict(), questions, llm), calls)
        before = llm.asked
        free = tune_without_gate(docs, sets, llm)
        add("NegativeSpace without the gate", run(docs, free, questions, llm), llm.asked - before)
        # Its tuning effort was spent earlier by the tune command, so no count is shown.
        add("NegativeSpace with the gate", run(docs, live, questions, llm))
    return rows
