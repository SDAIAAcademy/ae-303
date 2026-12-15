"""Helpers shared by every lab of AE-303 (standard library only).

Paths, quick mode, reference states, model access (a free hosted model, or the scripted
stand-in), a small evaluation harness, statistics, Arabic normalisation and a tracer.

    import evalkit as K
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

def _safe_streams() -> None:
    """A terminal whose code page lacks a character (a check mark on a Windows console) must not stop a run:
    such characters are replaced when printed. Notebooks and UTF-8 terminals are unaffected."""
    for stream in (sys.stdout, sys.stderr):
        try:
            if stream is not None and (stream.encoding or "").lower().replace("-", "") != "utf8":
                stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


_safe_streams()

LABS = Path(__file__).resolve().parent
DATA = LABS / "data"
CACHE = LABS / "cache"
ARTIFACTS = LABS / "artifacts"


def _load_env() -> None:
    env = LABS / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    try:  # Colab secrets
        from google.colab import userdata  # type: ignore

        os.environ.setdefault("OPENROUTER_API_KEY", userdata.get("OPENROUTER_API_KEY") or "")
    except Exception:
        pass


_load_env()

QUICK = os.environ.get("EVAL_QUICK", "0") == "1"
BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")
MODEL = os.environ.get("EVAL_MODEL", "google/gemma-4-31b-it:free")
GRADER_MODEL = os.environ.get("EVAL_GRADER_MODEL", "google/gemma-4-26b-a4b-it:free")
FALLBACKS = [m for m in os.environ.get("EVAL_FALLBACKS", "google/gemma-4-26b-a4b-it:free,nvidia/nemotron-3.5-super-vl:free").split(",") if m]
_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENROUTER_API_KEY") or ""
_STANDIN = os.environ.get("EVAL_STANDIN", "0") == "1" or not _KEY
USE_CACHE = os.environ.get("EVAL_CACHE", "1") == "1"
# The assistant and its agent sample at this temperature on a live model, so repeated trials differ; graders run at 0.
TEMPERATURE = float(os.environ.get("EVAL_TEMPERATURE", "0.7"))


def backend() -> str:
    """'standin' (the scripted stand-in model) or 'live' (a hosted model)."""
    return "standin" if _STANDIN else "live"


def pick(full, quick):
    """The small value in quick mode with a live model; the stand-in costs nothing, so it runs full size."""
    return quick if (QUICK and backend() == "live") else full


def check(ok: bool, what: str) -> None:
    """Print a self-check and stop the lab when it fails."""
    print(("✅ " if ok else "❌ ") + what)
    if not ok:
        raise AssertionError(what)


def reference(name: str):
    """A supplied reference state: data/reference/<name>.json."""
    return json.loads((DATA / "reference" / f"{name}.json").read_text(encoding="utf-8"))


def read_jsonl(path) -> list[dict]:
    p = Path(path)
    if not p.is_absolute():
        p = DATA / p
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_jsonl(path, rows: Iterable[dict]) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return p


def lab_dir(name: str) -> Path:
    """A fresh folder for one lab's outputs, under labs/artifacts/ (git ignores it)."""
    d = ARTIFACTS / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def stable_hash(*parts) -> int:
    h = hashlib.sha256("␟".join(str(p) for p in parts).encode("utf-8")).hexdigest()
    return int(h[:15], 16)


# ---------------------------------------------------------------- Arabic text and tokens

ARABIC_INDIC = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_DIACRITICS = re.compile(r"[ؗ-ًؚ-ْٰ]")
_ARABIC_LETTER = re.compile(r"[؀-ۿ]")


def normalize(text: str) -> str:
    """Normalise for comparison: digits to Western, thousands separators out, Arabic letter
    variants unified, diacritics and tatweel removed, case folded, spaces collapsed."""
    t = unicodedata.normalize("NFKC", text or "").translate(ARABIC_INDIC)
    t = _DIACRITICS.sub("", t).replace("ـ", "")
    t = re.sub("[إأآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    t = re.sub(r"(?<=\d)[,٬،](?=\d{3})", "", t)
    t = t.replace("٫", ".")
    return re.sub(r"\s+", " ", t).strip().casefold()


def arabic_share(text: str) -> float:
    letters = [ch for ch in text or "" if ch.isalpha()]
    return sum(bool(_ARABIC_LETTER.match(ch)) for ch in letters) / len(letters) if letters else 0.0


def detect_lang(text: str) -> str:
    return "ar" if arabic_share(text) >= 0.5 else "en"


def estimate_tokens(text: str) -> int:
    """A rough token estimate: about 4 Latin characters or 2.5 Arabic characters per token."""
    text = text or ""
    ar = sum(bool(_ARABIC_LETTER.match(ch)) for ch in text)
    return max(1, math.ceil((len(text) - ar) / 4 + ar / 2.5))


# ---------------------------------------------------------------- model access

@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    model: str
    tool_calls: list = field(default_factory=list)
    backend: str = "standin"


class _Ledger:
    def __init__(self):
        self.reset()

    def reset(self):
        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0

    def add(self, r: Reply):
        self.calls += 1
        self.input_tokens += r.input_tokens
        self.output_tokens += r.output_tokens

    def __repr__(self):
        return f"calls={self.calls} input_tokens={self.input_tokens} output_tokens={self.output_tokens}"


LEDGER = _Ledger()
_warned = False


def _switch_to_standin(reason: str) -> None:
    global _STANDIN, _warned
    _STANDIN = True
    if not _warned:
        print(f"⚠️  {reason}: switching to the scripted stand-in model for this session.")
        _warned = True


def _live(messages, model, temperature, tools, json_mode, seed) -> Reply:
    body = {"model": model, "messages": messages, "temperature": temperature}
    if seed is not None:
        body["seed"] = seed
    if tools:
        body["tools"] = tools
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    key = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    cached = CACHE / f"{key}.json"
    if USE_CACHE and cached.exists():
        d = json.loads(cached.read_text(encoding="utf-8"))
        return Reply(**{**d, "latency_ms": d["latency_ms"]})
    last = None
    for m in [model] + [f for f in FALLBACKS if f != model]:
        body["model"] = m
        req = urllib.request.Request(BASE_URL.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {_KEY}", "Content-Type": "application/json"})
        for attempt in range(3):
            t0 = time.perf_counter()
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    d = json.loads(resp.read().decode())
                ms = (time.perf_counter() - t0) * 1000
                msg = d["choices"][0]["message"]
                u = d.get("usage") or {}
                r = Reply(text=msg.get("content") or "", input_tokens=u.get("prompt_tokens", 0),
                          output_tokens=u.get("completion_tokens", 0), latency_ms=round(ms, 1), model=m,
                          tool_calls=msg.get("tool_calls") or [], backend="live")
                CACHE.mkdir(exist_ok=True)
                cached.write_text(json.dumps(r.__dict__, ensure_ascii=False), encoding="utf-8")
                return r
            except urllib.error.HTTPError as e:
                last = e
                if e.code in (401, 403):
                    raise PermissionError(f"the key was refused ({e.code})") from e
                if e.code in (429, 502, 503):
                    time.sleep(2 * (attempt + 1))
                    continue
                break
            except (urllib.error.URLError, TimeoutError) as e:
                last = e
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"no model answered: {last}")


def chat(messages: list[dict], *, model: str | None = None, temperature: float = 0.0, tools: list | None = None,
         json_mode: bool = False, seed: int | None = None, trial: int = 0, config: str = "A") -> Reply:
    """One chat-completions call. A hosted model when a key works, otherwise the scripted stand-in.

    `trial` and `config` only steer the stand-in; a live model samples by itself (keep the cache off
    with EVAL_CACHE=0 when you want fresh samples).
    """
    if backend() == "live":
        try:
            r = _live(messages, model or MODEL, temperature, tools, json_mode, seed)
            LEDGER.add(r)
            return r
        except PermissionError as e:
            _switch_to_standin(str(e))
        except RuntimeError as e:
            _switch_to_standin(str(e))
    import standin

    r = standin.complete(messages, tools=tools, trial=trial, config=config)
    LEDGER.add(r)
    return r


def parse_json(text: str):
    """The first JSON object in a reply, or None."""
    text = (text or "").strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


# ---------------------------------------------------------------- the harness

@dataclass
class Result:
    item: str
    check: str
    mode: str
    passed: bool
    detail: str = ""


class Suite:
    """A minimal evaluation harness: register checks, run them over items, report per failure mode.

        suite = K.Suite("day2")
        @suite.check(mode="malformed_reply")
        def parses(trace): return K.parse_json(trace["raw"]) is not None, "no JSON"
        report = suite.run(traces)
    """

    def __init__(self, name: str):
        self.name = name
        self.checks: list[tuple[str, str, Callable]] = []

    def check(self, mode: str, name: str | None = None):
        def deco(fn):
            self.checks.append((name or fn.__name__, mode, fn))
            return fn

        return deco

    def add(self, fn: Callable, mode: str, name: str | None = None):
        self.checks.append((name or fn.__name__, mode, fn))

    def run(self, items: list[dict], applies: Callable | None = None) -> "Report":
        out = []
        for it in items:
            for name, mode, fn in self.checks:
                try:
                    res = fn(it)
                except NotImplementedError:
                    raise
                except Exception as e:  # a check that crashes is a failing check, reported as such
                    res = (False, f"check crashed: {e!r}")
                if res is None:  # the check does not apply to this item
                    continue
                ok, detail = res if isinstance(res, tuple) else (bool(res), "")
                out.append(Result(it.get("id", "?"), name, mode, bool(ok), detail))
        return Report(self.name, out, len(items))


@dataclass
class Report:
    name: str
    results: list[Result]
    n_items: int

    def by_mode(self) -> dict[str, dict]:
        modes: dict[str, dict] = {}
        for r in self.results:
            m = modes.setdefault(r.mode, {"checked": 0, "passed": 0})
            m["checked"] += 1
            m["passed"] += r.passed
        for m in modes.values():
            m["pass_rate"] = round(m["passed"] / m["checked"], 3) if m["checked"] else None
        return modes

    def item_passed(self) -> dict[str, bool]:
        ok: dict[str, bool] = {}
        for r in self.results:
            ok[r.item] = ok.get(r.item, True) and r.passed
        return ok

    def failures(self, mode: str | None = None) -> list[Result]:
        return [r for r in self.results if not r.passed and (mode is None or r.mode == mode)]

    def table(self) -> str:
        rows = [f"{'failure mode':<22}{'checked':>8}{'passed':>8}{'pass rate':>11}"]
        for mode, m in sorted(self.by_mode().items()):
            rows.append(f"{mode:<22}{m['checked']:>8}{m['passed']:>8}{m['pass_rate']:>11.3f}")
        return "\n".join(rows)


# ---------------------------------------------------------------- statistics (standard library)

def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score interval for k successes out of n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def percentile(xs: list[float], q: float) -> float:
    """Linear-interpolation percentile, q in [0, 100] (the default method of numpy)."""
    s = sorted(xs)
    if not s:
        return float("nan")
    pos = (len(s) - 1) * q / 100
    lo, hi = math.floor(pos), math.ceil(pos)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def bootstrap(values: list[float], stat: Callable = lambda v: sum(v) / len(v), n: int = 2000, seed: int = 303,
              level: float = 0.95) -> tuple[float, float]:
    """Percentile bootstrap interval of a statistic of one sample."""
    rng = random.Random(seed)
    k = len(values)
    reps = sorted(stat([values[rng.randrange(k)] for _ in range(k)]) for _ in range(n))
    a = (1 - level) / 2
    return (reps[int(a * n)], reps[min(n - 1, int((1 - a) * n))])


def rogan_gladen(p_obs: float, tpr: float, tnr: float) -> float:
    """The true pass rate implied by an observed pass rate and the grader's TPR and TNR,
    where positive means 'passes'. Valid only when TPR + TNR > 1; clipped to [0, 1]."""
    if tpr + tnr <= 1:
        raise ValueError("TPR + TNR must be above 1: the grader is no better than chance")
    return min(1.0, max(0.0, (p_obs + tnr - 1) / (tpr + tnr - 1)))


# ---------------------------------------------------------------- a tracer

class Tracer:
    """Records spans of one run: name, inputs, outputs, duration. `to_dict()` is one trace."""

    def __init__(self, trace_id: str, **attributes):
        self.trace_id = trace_id
        self.attributes = attributes
        self.spans: list[dict] = []

    def span(self, name: str, **inputs):
        tracer = self

        class _Span:
            def __enter__(self_inner):
                self_inner.t0 = time.perf_counter()
                self_inner.record = {"name": name, "inputs": inputs, "outputs": {}}
                return self_inner.record

            def __exit__(self_inner, *exc):
                self_inner.record["duration_ms"] = round((time.perf_counter() - self_inner.t0) * 1000, 2)
                tracer.spans.append(self_inner.record)
                return False

        return _Span()

    def to_dict(self) -> dict:
        return {"trace_id": self.trace_id, "attributes": self.attributes, "spans": self.spans}


print(f"evalkit ready · model backend: {backend()}" + (f" ({MODEL})" if backend() == "live" else " (scripted stand-in, no model is called)")
      + (" · quick mode" if QUICK else ""))
