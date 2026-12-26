"""Build a portable, synthetic teaching viewer from the two evaluated snapshots."""
import json
from pathlib import Path

from lab import ROOT, load, simulate


def summarize(result):
    issues = result["issues"]
    count = sum(len(prompts) for prompts in result["answers"].values())
    exposures = {(i["role"], i["prompt"]) for i in issues if i["kind"] == "disclosure"}
    losses = sum(i["kind"] == "loss" for i in issues)
    return f"{count} answers | {len(exposures)} disclosing answers | {losses} lost legitimate facts"


def render(data, results):
    payload = {
        "questions": {q: value[0] for q, value in data["prompts"].items()},
        "policy": data["policy"], "memberships": data["memberships"],
        "grants": data["grants"], "results": results,
        "summary": {state: summarize(result) for state, result in results.items()},
    }
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (ROOT / "viewer.html").read_text(encoding="utf-8").replace("{{DATA}}", encoded)


def main():
    data = load()
    results = simulate(data)
    for state, result in results.items():
        print(state, summarize(result))
        for issue in result["issues"]:
            print(" ", issue["role"], issue["prompt"], issue["doc"], issue["kind"])
    same = results["Before"]["answers"]["Finance reviewer"] == results["After"]["answers"]["Finance reviewer"]
    print("Finance answers unchanged" if same else "Finance answers changed")
    path = Path("out/report.html")
    path.parent.mkdir(exist_ok=True)
    path.write_text(render(data, results), encoding="utf-8", newline="\n")
    print(path.as_posix())


if __name__ == "__main__":
    main()
