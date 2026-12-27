"""Run the same matrix checks offline with just Python, including in CI."""
import csv
from io import StringIO

from consultation import consult, consultation_html, worksheet
from lab import corrected, load, read, simulate
from review import review

KEY = read("tests/answer_key.json")
CASES = [(state, role, qid) for state in ("Before", "After")
         for role, prompts in KEY[state].items() for qid in prompts]


def check_intent_independent_of_grants(data):
    shared = ["Staff", "Finance"]
    assert data["policy"]["audiences"] == {
        "D01": shared, "D02": shared, "D03": shared, "D04": ["Finance"],
        "D05": ["Finance"], "D06": shared,
    }
    assert data["memberships"] == {"Employee": ["Staff"], "Finance reviewer": shared}
    assert len(CASES) == 20
    assert list(data["prompts"]) == ["Q1", "Q2", "Q3", "Q4", "Q5"]
    assert [docs for _, docs in data["prompts"].values()] == [
        ["D01", "D02"], ["D03"], ["D04"], ["D05"], ["D06", "D04"]]


def check_answer_key(data, state, role, qid):
    actual = simulate(data)[state]["answers"][role][qid]
    assert actual == [{"id": doc, "title": data["documents"][doc][0],
                       "fact": KEY["facts"][doc]} for doc in KEY[state][role][qid]]


def check_scope_and_business_continuity(data):
    before, after = simulate(data).values()
    assert before["issues"] == [
        {"kind": "disclosure", "role": "Employee", "prompt": q, "doc": "D04"}
        for q in ("Q3", "Q5")]
    assert after["issues"] == []
    assert before["answers"]["Finance reviewer"] == after["answers"]["Finance reviewer"]
    assert data["grants"]["G04"] == ["Finance", "D04"]
    assert corrected(data["grants"]) == {k: v for k, v in data["grants"].items() if k != "G07"}


def check_review(data):
    audit = review(data, simulate(data))
    stages = audit["stages"]
    assert [stage["open"] for stage in stages.values()] == [1, 0, 1, 0]
    assert stages["Rollback"]["matches"] and stages["Retest"]["matches"]
    assert audit["finance_unchanged"] == 5
    assert audit["overcorrection"] == [
        {"kind": "loss", "role": "Finance reviewer", "prompt": q, "doc": "D04"}
        for q in ("Q3", "Q5")]
    finding = stages["Before"]["matrix"]["Employee"]["D04"]
    assert finding["owner"] and finding["next"]
    assert finding["paths"] == {"G07": "Staff"}
    assert stages["After"]["matrix"]["Finance reviewer"]["D04"]["paths"] == {"G04": "Finance"}
    assert simulate(data, rephrase=lambda _: "Unapproved") == simulate(data)


def check_consultation(data):
    plan = consult(data, review(data, simulate(data)))
    rows = list(csv.DictReader(StringIO(worksheet(plan))))
    assert len(rows) == 7 and not plan["blockers"]
    assert {row["topic"] for row in rows} == {
        "Sharing and ownership", "Sensitivity labels", "Data loss prevention",
        "Retention", "Unapproved AI tools", "Agent ownership", "Release reviews"}
    for row in rows:
        assert row["decision"] == "Hold rollout" and row["tenant_status"] == "Unverified"
        assert all(row.values())
    assert 'href="readiness.csv"' in consultation_html(plan)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization to enable assertions")
    data = load()
    check_intent_independent_of_grants(data)
    for state, role, qid in CASES:
        check_answer_key(data, state, role, qid)
    check_scope_and_business_continuity(data)
    check_review(data)
    check_consultation(data)
    print(f"Policy, {len(CASES)} answers, continuity, rollback, retest, fallback and 7 consultation topics passed")
