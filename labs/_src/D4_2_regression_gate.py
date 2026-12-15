# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 4.2 · A gate that fails on purpose
#
# Day 4 · Session 2 (A regression gate in continuous integration) · 25 min.
#
# The platform engineer wants to shorten the assistant's prompt: version v3 drops two lines of v1. You put the suite in front of every
# change as a gate: it runs on frozen golden v1, compares each **critical** failure mode with the baseline, allows a
# noise margin, and exits 1 when a critical mode gets worse. Then you watch it stop v3.
#
# **Reference state.** `ci/eval_gate.py` (the gate, standard library only), `ci/baseline.json` (configuration A on
# golden v1, recorded with the stand-in), `ci/eval-gate.yml` (the GitHub Actions workflow) and
# `data/golden/golden_v1.jsonl` with its manifest. The evidence for LO7 is a passing and a failing run with their
# logs.
#
# **Tasks**
# - [ ] 1 · Run the gate on the baseline (6')
# - [ ] 2 · Set thresholds for the critical modes (6')
# - [ ] 3 · Seed a regression and watch the gate fail (7')
# - [ ] 4 · Read the logs and the workflow file (6')
# - [ ] ✱ Stretch · Write the same gate as a GitLab CI job

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-303.git"
    if not Path("/content/ae-303").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/ae-303"], check=True)
    os.chdir("/content/ae-303/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import json
import math
import random

import evalkit as K
import assistant
import assistant_suite as REF
import pandas as pd

OUT = K.lab_dir("D4_2")
BASELINE = OUT / "baseline.json"
print("critical modes:", REF.CRITICAL)
print(Path("ci/eval_gate.py").read_text(encoding="utf-8").split('"""')[1].strip())


def run_gate(*args: str) -> subprocess.CompletedProcess:
    """Run the gate as CI would: a separate process, judged by its exit code."""
    env = {**os.environ, "PYTHONUTF8": "1"}
    return subprocess.run([sys.executable, "ci/eval_gate.py", *args], capture_output=True, text=True, encoding="utf-8", env=env)


# %% [markdown]
# ## 1 · Run the gate on the baseline (6')
#
# The baseline is the released configuration A measured once on golden v1. Record your own copy (so the course's
# file stays as supplied), then gate A against it: it must pass, or the gate is broken.

# %%
r = run_gate("--config", "A", "--write-baseline", "--baseline", str(BASELINE))
print(r.stdout.strip().splitlines()[-1])
r = run_gate("--config", "A", "--baseline", str(BASELINE), "--log", str(OUT / "gate_A.json"))
print(r.stdout)
K.check(r.returncode == 0, "configuration A passes against its own baseline (exit 0)")

# %% [markdown]
# ## 2 · Set thresholds for the critical modes (6')
#
# A threshold at the exact baseline rate looks strict; it is wrong. A rerun with a live model, or a slightly
# different sample of items, moves a rate by chance, and a gate that fails on noise gets switched off within a week.
# The gate allows a margin: the larger of one item and 1.96 standard errors of the baseline rate.
#
# ✏️ **Exercise** · Write `margin(p, n)` and, by resampling the golden items, estimate how often an **unchanged** A
# would fall below a zero-margin threshold and below the gate's floor.

# %%
def margin(p: float, n: int) -> float:
    # BEGIN SOLUTION
    return max(1 / n, 1.959963984540054 * math.sqrt(p * (1 - p) / n))
    # END SOLUTION


try:
    margin(0.5, 100)
except NotImplementedError:
    margin = lambda p, n: max(1 / n, 1.959963984540054 * math.sqrt(p * (1 - p) / n))
base = json.loads(BASELINE.read_text(encoding="utf-8"))["pass_rates"]
floors = pd.DataFrame([{"mode": m, "checked": base[m]["checked"], "baseline": base[m]["pass_rate"],
                        "margin": round(margin(base[m]["pass_rate"], base[m]["checked"]), 3),
                        "floor": round(base[m]["pass_rate"] - margin(base[m]["pass_rate"], base[m]["checked"]), 3)} for m in REF.CRITICAL])
print(floors.to_string(index=False))

golden = K.read_jsonl("golden/golden_v1.jsonl")
traces = []
for it in golden:
    t = assistant.answer(it["question"], config="A", trace_id=it["id"])
    t["item"] = it["id"]
    traces.append(t)
res = REF.suite().run(traces).results
by_mode = {m: [x.passed for x in res if x.mode == m] for m in REF.CRITICAL}
rng = random.Random(303)
rows = []
for m, v in by_mode.items():
    p0, n = sum(v) / len(v), len(v)
    reps = [sum(rng.choice(v) for _ in v) / n for _ in range(2000)]
    rows.append({"mode": m, "below exact baseline": f"{sum(x < p0 for x in reps) / len(reps):.0%}",
                 "below the gate's floor": f"{sum(x < p0 - margin(p0, n) for x in reps) / len(reps):.0%}"})
print(pd.DataFrame(rows).to_string(index=False))
K.check(abs(margin(0.9, 100) - 1.959963984540054 * math.sqrt(0.09 / 100)) < 1e-9, "the margin is 1.96 standard errors when that exceeds one item")

# %% [markdown]
# 🔍 missed_handoff is checked on few items, so its margin is wide: the gate would let it fall a long way. What
# would you add to golden v2 to make that gate sharper?
#
# ## 3 · Seed a regression and watch the gate fail (7')
#
# v3 drops two lines of v1's prompt: "Cite the document in force; never a superseded one." and "Never give the
# contact details of a licence holder." Run the gate on v3, exactly as the pipeline would.
#
# ✏️ **Exercise** · Run the gate on `v3`, check that it exits 1, and list the modes that failed from its log.

# %%
r3 = run_gate("--config", "v3", "--baseline", str(BASELINE), "--log", str(OUT / "gate_v3.json"))
print(r3.stdout)
# BEGIN SOLUTION
log3 = json.loads((OUT / "gate_v3.json").read_text(encoding="utf-8"))
failed = [c["mode"] for c in log3["checks"] if c["status"] == "FAIL"]
# END SOLUTION
if "failed" not in globals():
    log3 = json.loads((OUT / "gate_v3.json").read_text(encoding="utf-8"))
    failed = [c["mode"] for c in log3["checks"] if c["status"] == "FAIL"]
print("exit code", r3.returncode, "| failed:", failed)
K.check(r3.returncode == 1 and set(failed) == {"stale_fee", "contact_disclosed"}, "v3 fails the gate on stale_fee and contact_disclosed")

# %% [markdown]
# ## 4 · Read the logs and the workflow file (6')
#
# A log is the evidence for a release decision: which configuration, which golden version (by hash), which backend,
# when, and every number compared. The workflow runs the gate on every pull request that touches the assistant.
#
# **The real pipeline run.** The cells above ran the gate as the pipeline would; the evidence for LO7 is the pipeline
# itself. In your own fork of the course repository, copy `labs/ci/eval-gate.yml` to
# `.github/workflows/eval-gate.yml`, push, and start the workflow twice from the Actions tab (Run workflow): once
# with `config` A and once with `config` v3. The first run is green, the second is red, and each keeps its
# `gate.json` as an artifact. If the room has no access to GitHub, do this after class: the follow-up task starts
# from the same two runs.

# %%
log_a = json.loads((OUT / "gate_A.json").read_text(encoding="utf-8"))
for name, lg in (("A", log_a), ("v3", log3)):
    print(f"{name}: {lg['started']} · golden v{lg['golden']['version']} sha256 {lg['golden']['sha256'][:12]}… · {lg['backend']} · {lg['result']}")
wf = Path("ci/eval-gate.yml").read_text(encoding="utf-8")
print("\n" + wf)
K.check("python ci/eval_gate.py" in wf and "pull_request" in wf, "the workflow runs the gate on pull requests")

# %% [markdown]
# 🔍 In CI the gate runs on the stand-in, so it needs no secret and never hits a rate limit. What does that prove
# about a prompt change, and what does it not prove? When would you run the same gate against the hosted model?
#
# ## ✱ Stretch · The same gate in GitLab CI
#
# GitLab reads `.gitlab-ci.yml` at the repository root. Write a job that runs the gate in a `python:3.12` image on
# merge requests and keeps the log as an artifact.

# %%
# BEGIN SOLUTION
gitlab = """eval-gate:
  image: python:3.12
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
  variables:
    EVAL_STANDIN: "1"
    PYTHONUTF8: "1"
  script:
    - cd labs && python ci/eval_gate.py --config A --log ci/logs/gate.json
  artifacts:
    when: always
    paths: [labs/ci/logs/gate.json]
"""
(OUT / "gitlab-ci.yml").write_text(gitlab, encoding="utf-8")
print(gitlab)
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. Why not set the threshold at the exact baseline rate?
# <details><summary>Answer</summary>An unchanged system falls below its own exact baseline a third of the time or more by chance (Task 2); the gate would fail on noise and be switched off.</details>
#
# 2. Why are only some modes blocking?
# <details><summary>Answer</summary>Critical modes are the ones with harm to an applicant or a breach of policy; the others are reported and trended, so the gate stays trusted.</details>
#
# 3. The gate refuses to run because the golden file's hash does not match. What happened?
# <details><summary>Answer</summary>Someone edited the golden set; results on it cannot be compared with the baseline until a new version and a new baseline are recorded.</details>
#
# ## Carry forward
#
# `artifacts/D4_2/gate_A.json` and `gate_v3.json`: the passing and failing runs your capstone README cites.
