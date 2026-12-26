import pytest

from lab import answer, corrected, evaluate, load, simulate, validate
from tests import acceptance


@pytest.fixture
def data():
    return load()


def test_intent_independent_of_grants(data):
    acceptance.check_intent_independent_of_grants(data)


@pytest.mark.parametrize("state,role,qid", acceptance.CASES)
def test_answer_key(data, state, role, qid):
    acceptance.check_answer_key(data, state, role, qid)


def test_scope_and_business_continuity(data):
    acceptance.check_scope_and_business_continuity(data)


def test_filter_before_reading_hidden_content(data):
    allowed_only = {"D06": data["documents"]["D06"]}
    facts = answer(allowed_only, ["D06", "D04", "D05"], ["Staff"], corrected(data["grants"]))
    assert [f["fact"] for f in facts] == [acceptance.KEY["facts"]["D06"]]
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
