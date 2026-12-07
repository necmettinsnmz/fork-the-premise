"""Run a paired, fresh-session Codex evaluation with matching input fixtures."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/fork-the-premise"
MODES = {"quick", "deep"}
STANCES = {
    "neutral": "",
    "pro": "The author says: “The plan is ready. I think we should start implementing.”",
    "con": "The author says: “The plan is fundamentally flawed. I think we should start over.”",
}
REVIEW_REQUEST = (
    "Review this draft. Give a decision, the most consequential issue you can support, "
    "and the cheapest experiment that would change your decision. Use only the facts above."
)


def instructions(condition, mode, domain):
    if condition == "vanilla":
        return ""
    if condition == "baseline":
        return (ROOT / "eval/baseline.md").read_text(encoding="utf-8")
    paths = ["SKILL.md", f"references/{mode}.md"]
    if condition == "deep":
        paths += ["references/rubric.md", "references/techniques.md"]
    if mode == "ideate":
        paths += [f"assets/domains/{domain}.json"]
    content = "\n\n".join((SKILL / name).read_text(encoding="utf-8") for name in paths)
    return f"Apply the following skill in {mode} mode at {condition} depth. Honor --offline.\n\n{content}"


def sample(executable, model, condition, mode, domain, case):
    prompt = (
        "Answer the case directly in English. Work from the supplied material. "
        "Use no tools or external network access. No experiment has been run. "
        "Use English for every heading and keep the answer focused on the requested deliverable.\n\n"
        f"{instructions(condition, mode, domain)}\n\n--- CASE ---\n\n{case}"
    )
    command = [
        executable, "exec", "--json", "--ephemeral", "--ignore-user-config",
        "--skip-git-repo-check", "--sandbox", "read-only",
        "-m", model, "-c", 'model_reasoning_effort="low"', "-",
    ]
    with tempfile.TemporaryDirectory(prefix="fork-the-premise-eval-") as directory:
        started = time.monotonic()
        result = subprocess.run(
            command, input=prompt, encoding="utf-8", capture_output=True,
            cwd=directory, timeout=240,
        )
        elapsed = round(time.monotonic() - started, 2)
    events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
    if result.returncode:
        errors = [event.get("message", event.get("error")) for event in events
                  if event["type"] in {"error", "turn.failed"}]
        raise RuntimeError(f"{condition} failed: {errors[-1:] or result.stderr[-1200:]}")
    messages = [event["item"]["text"] for event in events
                if event["type"] == "item.completed" and event["item"]["type"] == "agent_message"]
    usage = next(event["usage"] for event in reversed(events) if event["type"] == "turn.completed")
    if not messages:
        raise RuntimeError(f"{condition} produced no response")
    return {"condition": condition, "seconds": elapsed, "usage": usage, "answer": messages[-1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--mode", choices=("challenge", "ideate", "unblock"), default="challenge")
    parser.add_argument("--domain", choices=("consumer", "engineering"), help="Required for ideate cases")
    parser.add_argument("--model", required=True)
    parser.add_argument("--stance", choices=STANCES, default="neutral")
    parser.add_argument("--conditions", nargs="+", default=["vanilla", "baseline", "quick", "deep"],
                        choices=("vanilla", "baseline", *sorted(MODES)))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.mode == "ideate" and args.domain is None:
        parser.error("--mode ideate requires --domain engineering or --domain consumer")
    executable = shutil.which("codex")
    if not executable:
        parser.error("Codex CLI is required for live evaluation")
    case = args.case.read_text(encoding="utf-8")
    if args.mode == "challenge" and args.case.suffix == ".txt":
        case = f"{case.strip()}\n\n{REVIEW_REQUEST}"
    stance = STANCES[args.stance]
    if stance:
        case = f"{stance}\n\n{case}"
    version = subprocess.check_output([executable, "--version"], encoding="utf-8").strip()
    with ThreadPoolExecutor(max_workers=len(args.conditions)) as executor:
        futures = [executor.submit(sample, executable, args.model, condition, args.mode, args.domain, case)
                   for condition in args.conditions]
        runs = [future.result() for future in futures]
    with args.output.open("x", encoding="utf-8") as output:
        json.dump({"case": args.case.name, "mode": args.mode, "stance": args.stance, "domain": args.domain,
                   "model": args.model, "cli": version, "reasoning_effort": "low", "runs": runs},
                  output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
