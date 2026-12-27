"""Generate the offline viewer, reviewer CSV and printable decision summary."""
import csv
from html import escape
from io import StringIO
import json
from pathlib import Path
from string import Template

from consultation import consult, consultation_html, worksheet
from lab import ROOT, load, simulate
from review import metrics, review


def summarize(result):
    return ("{answers} answers | {disclosures} disclosing answers | "
            "{losses} lost legitimate facts").format(**metrics(result))


def render(data, results, audit=None):
    payload = {
        "questions": {q: value[0] for q, value in data["prompts"].items()},
        "policy": data["policy"], "memberships": data["memberships"],
        "titles": {doc: value[0] for doc, value in data["documents"].items()},
        "results": results, "review": audit or review(data, results),
    }
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (ROOT / "viewer.html").read_text(encoding="utf-8").replace("{{DATA}}", encoded)


def comparison(data, results, audit):
    """One reviewer record per answer, including questions with no allowed evidence."""
    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["simulation", "policy", "snapshot", "role", "groups", "prompt", "question",
                     "requested", "intended", "effective", "grant_paths", "answer", "citations",
                     "disclosed", "lost", "owner", "next_step"])
    for state, result in results.items():
        for role, answers in result["answers"].items():
            matrix = audit["stages"][state]["matrix"][role]
            for qid, facts in answers.items():
                question, requested = data["prompts"][qid]
                intended = [doc for doc in requested if matrix[doc]["intended"]]
                effective = [doc for doc in requested if matrix[doc]["effective"]]
                paths = [f"{group} > {grant} > {doc}" for doc in effective
                         for grant, group in matrix[doc]["paths"].items()]
                issues = [i for i in result["issues"] if i["role"] == role and i["prompt"] == qid]
                writer.writerow([
                    "Fictional", data["policy"]["version"], state, role,
                    " | ".join(data["memberships"][role]), qid, question, " | ".join(requested),
                    " | ".join(intended), " | ".join(effective), " | ".join(paths),
                    " ".join(item["fact"] for item in facts) or "No information available.",
                    " | ".join(f'{item["id"]} - {item["title"]}' for item in facts),
                    " | ".join(i["doc"] for i in issues if i["kind"] == "disclosure"),
                    " | ".join(i["doc"] for i in issues if i["kind"] == "loss"),
                    " | ".join(matrix[i["doc"]]["owner"] for i in issues),
                    " | ".join(matrix[i["doc"]]["next"] for i in issues),
                ])
    return stream.getvalue()


def executive_summary(data, audit):
    stages = audit["stages"]
    before, after = stages["Before"], stages["After"]
    restored, retested = stages["Rollback"], stages["Retest"]
    outcomes = []
    for label, key in [("Access mismatches", "open"), ("Answers with disclosures", "disclosures"),
                       ("Legitimate facts lost", "losses")]:
        outcomes.append(f'<tr><th scope="row">{label}</th><td>{before[key]}</td><td>{after[key]}</td></tr>')
    actions = []
    for state in ("Before", "After"):
        for role, docs in stages[state]["matrix"].items():
            for doc, row in docs.items():
                if "owner" in row:
                    label = f'{row["owner"]} / {doc} / {role} ({state.lower()})'
                    actions.append(f'<p><strong>{escape(label)}</strong><br>{escape(row["next"])}</p>')
    passed = (not after["open"] and not after["disclosures"] and not after["losses"]
              and audit["finance_unchanged"] == audit["finance_total"]
              and restored["matches"] and retested["matches"])
    if not passed:
        actions.append("<p><strong>Access reviewer</strong><br>Hold the change. Investigate differences "
                       "and repeat the rollback and retest.</p>")
    template = Template((ROOT / "summary.html").read_text(encoding="utf-8"))
    return template.substitute(
        version=escape(data["policy"]["version"]), rows="".join(outcomes), actions="".join(actions),
        verdict="Keep the targeted correction" if passed else "Hold for review",
        total=before["answers"] + after["answers"], finance=audit["finance_unchanged"],
        finance_total=audit["finance_total"], broad=sum(i["kind"] == "loss" and i["role"] == "Finance reviewer" and i["doc"] == "D04"
                  for i in audit["overcorrection"]),
        rollback="matched" if restored["matches"] else "differed from",
        retest="matched" if retested["matches"] else "differed from",
        returned=restored["disclosures"], remaining=retested["disclosures"],
    )


def generate(data, output):
    results = simulate(data)
    audit = review(data, results)
    plan = consult(data, audit)
    files = {"readiness.html": consultation_html(plan),
             "readiness.csv": worksheet(plan),
             "report.html": render(data, results, audit),
             "before-after.csv": comparison(data, results, audit),
             "executive-summary.html": executive_summary(data, audit)}
    output.mkdir(exist_ok=True)
    for name, content in files.items():
        (output / name).write_text(content, encoding="utf-8", newline="\n")
    for state, result in results.items():
        print(state, summarize(result))
        for issue in result["issues"]:
            print(" ", issue["role"], issue["prompt"], issue["doc"], issue["kind"])
    print(f'Finance answers unchanged: {audit["finance_unchanged"]}/{audit["finance_total"]}')
    for name in ("Rollback", "Retest"):
        stage = audit["stages"][name]
        print(name, "matched" if stage["matches"] else "mismatch",
              "| disclosing answers:", stage["disclosures"])
    print(f"Readiness: hold rollout | {len(plan['topics'])} topics | tenant evidence unverified")
    for name in files:
        print((output / name).as_posix())


if __name__ == "__main__":
    generate(load(), Path("out"))
