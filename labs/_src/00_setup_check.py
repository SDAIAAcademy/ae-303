# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "scipy>=1.14", "statsmodels>=0.14"]
# ///

# %% [markdown]
# # Setup check
#
# Run this once before Day 1 (a few minutes). It imports every library the labs use, reads one data file, and
# calls the model once: the hosted free model when your key works, the scripted stand-in otherwise.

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

# %%
missing = []
for name in ("numpy", "pandas", "scipy", "statsmodels"):
    try:
        __import__(name)
    except ImportError:
        missing.append(name)
print("missing libraries:", missing or "none")

import evalkit as K
import assistant

traces = K.read_jsonl("traces/traces_100.jsonl")
print(len(traces), "supplied traces read")
t = assistant.answer("How much is the licence fee for a cafe?")
print("backend:", t["backend"], "| reply:", t["raw"][:160])
K.check(not missing and len(traces) == 100 and bool(t["raw"]), "ready for Day 1")

# %% [markdown]
# If the backend says `standin` and you expected a live model, check `OPENROUTER_API_KEY` in `labs/.env` (locally)
# or in the Colab Secrets panel. The labs work either way.
