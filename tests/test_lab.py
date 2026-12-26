import pytest

from lab import answer, corrected, evaluate, load, read, simulate, validate

KEY = read("tests/answer_key.json")
CASES = [(state, role, qid) for state in ("Before", "After")
         for role, prompts in KEY[state].items() for qid in prompts]


@pytest.fixture
def data():
    return load()


def test_intent_independent_of_grants(data):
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


@pytest.mark.parametrize("state,role,qid", CASES)
def test_answer_key(data, state, role, qid):
    actual = simulate(data)[state]["answers"][role][qid]
    assert actual == [{"id": doc, "title": data["documents"][doc][0],
                       "fact": KEY["facts"][doc]} for doc in KEY[state][role][qid]]


def test_scope_and_business_continuity(data):
    before, after = simulate(data).values()
    assert before["issues"] == [
        {"kind": "disclosure", "role": "Employee", "prompt": q, "doc": "D04"}
        for q in ("Q3", "Q5")]
    assert after["issues"] == []
    assert before["answers"]["Finance reviewer"] == after["answers"]["Finance reviewer"]
    assert data["grants"]["G04"] == ["Finance", "D04"]
    assert corrected(data["grants"]) == {k: v for k, v in data["grants"].items() if k != "G07"}


def test_filter_before_reading_hidden_content(data):
    allowed_only = {"D06": data["documents"]["D06"]}
    facts = answer(allowed_only, ["D06", "D04", "D05"], ["Staff"], corrected(data["grants"]))
    assert [f["fact"] for f in facts] == [KEY["facts"]["D06"]]
    assert answer({}, [], [], {}) == []


def test_detect_overcorrection_and_restore(data):
    grants = corrected(data["grants"])
    restored = {**grants, "G07": ["Staff", "D04"]}
    assert evaluate(data, restored) == simulate(data)["Before"]
    del grants["G04"]
    assert evaluate(data, grants)["issues"] == [
        {"kind": "loss", "role": "Finance reviewer", "prompt": q, "doc": "D04"}
        for q in ("Q3", "Q5")]


@pytest.mark.parametrize("problem", ["group", "document", "duplicate", "unmapped"])
def test_invalid_fixture(data, problem):
    if problem == "group":
        data["memberships"]["Finance reviewer"].remove("Finance")
    elif problem == "document":
        del data["documents"]["D04"]
    elif problem == "duplicate":
        data["grants"]["G08"] = ["Staff", "D04"]
    else:
        data["prompts"]["Q6"] = ["Unknown?", []]
    with pytest.raises(ValueError):
        validate(data)
