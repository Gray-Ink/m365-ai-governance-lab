"""Run the same matrix checks offline with just Python, including in CI."""
from lab import corrected, load, read, simulate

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


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization to enable assertions")
    data = load()
    check_intent_independent_of_grants(data)
    for state, role, qid in CASES:
        check_answer_key(data, state, role, qid)
    check_scope_and_business_continuity(data)
    print(f"Policy, {len(CASES)} answers and continuity checks passed")
