"""Paired extension of the early-selection pilot. Run with the repository Python."""
from pathlib import Path
import json
import shutil
import runpy
import secrets
from concurrent.futures import ThreadPoolExecutor

here = Path(__file__).resolve().parent
prior = here.parent / "early-selection"
h = runpy.run_path(str(prior / "deep/run.py"))
h["LENSES"].extend([
    "Trace the strongest counterexample or failure under ordinary operation; propose a way to discriminate it.",
    "Transfer a mechanism from a different domain, checking feasibility and how it changes the decision.",
])
cases = json.loads((prior / "tasks.json").read_text(encoding="utf8"))
with ThreadPoolExecutor(4) as pool:
    jobs = []
    for case, brief in cases.items():
        out = here / "four" / case
        out.mkdir(parents=True, exist_ok=True)
        for i in (1, 2):
            shutil.copyfile(prior / "deep/multi" / case / f"reviewer-{i}.json", out / f"reviewer-{i}.json")
        for lens in (2, 3):
            if not (out / f"reviewer-{lens+1}.json").exists():
                jobs.append(pool.submit(h["review"], case, brief, "multi", lens, out))
    for job in jobs:
        job.result()
    jobs = [pool.submit(h["judge"], brief, "multi", here / "four" / case, 4)
            for case, brief in cases.items() if not (here / "four" / f"{case}.txt").exists()]
    for job in jobs:
        job.result()

outer = runpy.run_path(str(prior / "judge.py"))
assess = outer["assess"]
assess.__globals__["HERE"] = here
(here / "judgments").mkdir(exist_ok=True)
with ThreadPoolExecutor(4) as pool:
    jobs = []
    for case, brief in cases.items():
        arms = ["../early-selection/short", "../early-selection/prototype", "../early-selection/deep/multi", "four"]
        secrets.SystemRandom().shuffle(arms)
        for repeat, order in enumerate((arms, arms[::-1]), 1):
            jobs.append(pool.submit(assess, case, brief, order, repeat))
    for job in jobs:
        job.result()
