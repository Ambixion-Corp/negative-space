"""Small Gemini REST client: disk cache, request pacing, retries. Standard library only."""
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

from .engine import ROOT

URL = "https://generativelanguage.googleapis.com/v1beta/models/"


class Gemini:
    def __init__(self):
        self.key = os.environ.get("GEMINI_API_KEY")
        if not self.key:
            raise SystemExit("GEMINI_API_KEY is not set. Put it in .env and run: "
                             "uv run --no-project --env-file .env python -m negativespace --gemini <command>")
        self.model = os.environ.get("NS_MODEL", "gemini-3.5-flash-lite")
        self.embedder = os.environ.get("NS_EMBED_MODEL", "gemini-embedding-2")
        self.gap = 60 / float(os.environ.get("NS_REQUESTS_PER_MINUTE", "10"))
        self.last = 0.0
        self.asked = 0  # every request, cached or not, so tuning effort can be compared fairly
        self.left = int(os.environ.get("NS_MAX_CALLS", "300"))
        self.cache = ROOT / ".cache"
        self.cache.mkdir(exist_ok=True)

    def _post(self, path, body, reuse=True):
        self.asked += 1
        raw = json.dumps(body, sort_keys=True).encode()
        file = self.cache / (hashlib.sha256(path.encode() + raw).hexdigest() + ".json")
        if reuse and file.exists():
            return json.loads(file.read_text())
        req = urllib.request.Request(URL + path, raw, {"Content-Type": "application/json",
                                                      "x-goog-api-key": self.key})
        for attempt in range(5):
            if self.left <= 0:
                raise SystemExit("Call limit for this run reached. Finished calls are cached; rerun to resume, "
                                 "or raise NS_MAX_CALLS.")
            self.left -= 1
            time.sleep(max(0, self.last + self.gap - time.monotonic()))
            self.last = time.monotonic()
            try:
                with urllib.request.urlopen(req, timeout=90) as r:
                    data = json.load(r)
                tmp = file.with_suffix(".tmp")
                tmp.write_text(json.dumps(data))
                tmp.replace(file)
                return data
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")[:600]
                if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                    raise SystemExit(f"Gemini error {e.code}: {detail}\nFinished calls are cached; rerun to resume.")
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt == 4:
                    raise SystemExit(f"Gemini unreachable: {e}")
            time.sleep(min(60, 5 * 2 ** attempt))

    def ask(self, prompt, schema):
        data = self._post(f"{self.model}:generateContent", {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json",
                                 "responseJsonSchema": schema}})
        try:
            return json.loads(reply_text(data))
        except (KeyError, IndexError, ValueError) as e:
            raise SystemExit(f"Gemini returned no usable answer ({e!r}): {json.dumps(data)[:400]}")

    def embed(self, texts):
        out = []
        for i in range(0, len(texts), 50):
            data = self._post(f"{self.embedder}:batchEmbedContents", {"requests": [
                {"model": f"models/{self.embedder}", "content": {"parts": [{"text": t}]},
                 "outputDimensionality": 768} for t in texts[i:i + 50]]})
            out += [e["values"] for e in data["embeddings"]]
        return out

    def chat(self, system, turns, temperature):
        """Free-form call for DSPy. Only temperature 0 is served from the cache, so retries can differ."""
        body = {"contents": [{"role": r, "parts": [{"text": t}]} for r, t in turns],
                "generationConfig": {"temperature": temperature}}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        data = self._post(f"{self.model}:generateContent", body, reuse=temperature == 0)
        try:
            return reply_text(data)
        except (KeyError, IndexError) as e:
            raise SystemExit(f"Gemini returned no usable answer ({e!r}): {json.dumps(data)[:400]}")


def reply_text(data):
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))
